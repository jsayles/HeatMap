import asyncio
import json
import time

from django.http import HttpResponse, StreamingHttpResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from sensor.reader import reader

WINDOW_SECONDS = 60
TICK_SECONDS = 0.2


def live(request):
    reader.start()
    return render(request, 'sensor/live.html', {'window_seconds': WINDOW_SECONDS})


async def stream(request):
    """Server-sent events: every tick, the port and new samples as [time, value, min, max]."""
    reader.start()

    async def events():
        cutoff = time.time() - WINDOW_SECONDS
        new = [s for s in reader.since(0) if s[1] >= cutoff]
        last = 0
        while True:
            if new:
                last = new[-1][0]
            payload = {'port': reader.port, 'samples': [list(s[1:]) for s in new]}
            yield f'data: {json.dumps(payload)}\n\n'
            await asyncio.sleep(TICK_SECONDS)
            new = reader.since(last)

    return StreamingHttpResponse(
        events(), content_type='text/event-stream', headers={'Cache-Control': 'no-cache'}
    )


@require_POST
def reset(request):
    """Clear the board's calibration (its min and max)."""
    if reader.send('reset'):
        return HttpResponse(status=204)
    return HttpResponse('The board is not connected.', status=503)
