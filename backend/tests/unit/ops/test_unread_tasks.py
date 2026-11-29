# ABOUTME: The suite's guard on asyncio tasks that fail with nobody reading the failure: ours fail the run, and
# ABOUTME: LangChain's known sibling task from a parallel stream whose branch raised is let through.

import asyncio
import gc

from langchain_core.runnables import RunnableGenerator, RunnableParallel

from tests import conftest


async def test_a_task_of_ours_that_fails_unread_is_caught():
    async def fails():
        raise RuntimeError("nobody reads this")

    task = asyncio.get_running_loop().create_task(fails())
    await asyncio.sleep(0)
    del task
    gc.collect()
    caught, conftest.unread[:] = list(conftest.unread), []
    assert len(caught) == 1 and "nobody reads this" in caught[0]


async def test_langchains_sibling_task_left_by_a_failing_parallel_stream_is_let_through():
    async def ends(chunks):
        async for _ in chunks:
            pass
        return
        yield

    async def fails(chunks):
        async for _ in chunks:
            pass
        raise ValueError("branch failed")
        yield

    parallel = RunnableParallel(ends=RunnableGenerator(ends), fails=RunnableGenerator(fails))
    for _ in range(10):  # set order decides whether the sibling is left; ten tries leave it almost always
        try:
            async for _ in parallel.astream("hi"):
                pass
        except ValueError:
            pass
        gc.collect()
    assert conftest.unread == []
