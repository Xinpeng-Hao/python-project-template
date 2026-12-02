from collections.abc import Awaitable, Callable

from ....gen import probe_pb2, probe_pb2_grpc


class ProbeService(probe_pb2_grpc.ProbeServiceServicer):
    def __init__(self, process: Callable[[str], Awaitable[str]]) -> None:
        self._process = process

    async def Check(self, request, context):
        return probe_pb2.CheckReply(message=await self._process(request.text))

    async def Watch(self, request, context):
        yield probe_pb2.CheckReply(message="accepted")
        yield probe_pb2.CheckReply(message=await self._process(request.text))
