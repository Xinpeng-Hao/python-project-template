"""Nacos naming operations based on the verified Python/Go interoperability demo."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from v2.nacos import NacosNamingService


@asynccontextmanager
async def naming_client(
    address: str, *, namespace: str = "public"
) -> AsyncIterator[NacosNamingService]:
    from v2.nacos import ClientConfigBuilder, NacosNamingService

    config = ClientConfigBuilder().server_address(address).namespace_id(namespace).build()
    async with asyncio.timeout(15):
        naming = await NacosNamingService.create_naming_service(config)
    try:
        yield naming
    finally:
        async with asyncio.timeout(10):
            await naming.shutdown()


@asynccontextmanager
async def registered_instance(
    naming: NacosNamingService, service: str, host: str, port: int
) -> AsyncIterator[None]:
    from v2.nacos import DeregisterInstanceParam, RegisterInstanceParam

    instance = {"service_name": service, "ip": host, "port": port, "cluster_name": "DEFAULT"}
    if not await naming.register_instance(
        RegisterInstanceParam(**instance, metadata={"kind": "grpc"})
    ):
        raise RuntimeError(f"Nacos registration failed: {service}")
    try:
        yield
    finally:
        if not await naming.deregister_instance(DeregisterInstanceParam(**instance)):
            raise RuntimeError(f"Nacos deregistration failed: {service}")


class Discovery:
    def __init__(self, naming: NacosNamingService, service: str) -> None:
        self._naming = naming
        self._service = service
        self._next = 0
        self._lock = asyncio.Lock()

    async def next_address(self) -> str:
        """Refresh healthy instances and rotate across the current addresses."""
        from v2.nacos import ListInstanceParam

        async with self._lock:
            instances = await self._naming.list_instances(
                ListInstanceParam(service_name=self._service, healthy_only=True, subscribe=False)
            )
            addresses = sorted(
                {
                    f"[{item.ip}]:{item.port}" if ":" in item.ip else f"{item.ip}:{item.port}"
                    for item in instances
                    if item.enabled and item.healthy and item.metadata.get("kind") == "grpc"
                }
            )
            if not addresses:
                raise LookupError(f"No healthy gRPC instances for {self._service}")
            address = addresses[self._next % len(addresses)]
            self._next += 1
            return address
