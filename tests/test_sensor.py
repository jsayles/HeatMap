import pytest

from sensor import views
from sensor.reader import parse_line


@pytest.fixture
def idle_reader(monkeypatch):
    monkeypatch.setattr(views.reader, 'start', lambda: None)
    return views.reader


def test_parse_line_reads_value_and_calibration_from_firmware_output():
    assert parse_line('(17889,17633,18017)\r\n') == (17889, 17633, 18017)
    assert parse_line('17889,17633,18017') == (17889, 17633, 18017)
    assert parse_line('Auto-reload is on.') is None
    assert parse_line('(1,2)') is None
    assert parse_line('') is None


def test_live_page_renders(launched_client, idle_reader):
    response = launched_client.get('/live/')

    assert response.status_code == 200
    assert 'Reset calibration' in response.content.decode()


def test_reset_sends_reset_to_the_board(launched_client, idle_reader, monkeypatch):
    sent = []
    monkeypatch.setattr(idle_reader, 'send', lambda command: sent.append(command) or True)

    assert launched_client.post('/live/reset/').status_code == 204
    assert sent == ['reset']


def test_reset_without_a_board_says_so(launched_client, idle_reader, monkeypatch):
    monkeypatch.setattr(idle_reader, 'send', lambda command: False)

    response = launched_client.post('/live/reset/')
    assert response.status_code == 503
