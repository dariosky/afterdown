from types import SimpleNamespace
from unittest.mock import Mock

from afterdown.core import dropboxsync


def test_filter_torrent_files():
    files = [SimpleNamespace(path_lower='/a.torrent'),
             SimpleNamespace(path_lower='/b.txt'),
             SimpleNamespace(path_lower='/c.magnet')]
    assert list(dropboxsync.filtered(files)) == [files[0], files[2]]


def test_torrent_submission_and_archive(monkeypatch):
    client = Mock()
    client.files_download.return_value = (None, SimpleNamespace(content=b'test torrent'))

    def submit(args):
        with open(args[2], 'rb') as file:
            assert file.read() == b'test torrent'

    monkeypatch.setattr(dropboxsync, 'check_output', submit)
    meta = SimpleNamespace(path_display='/incoming/a.torrent', id='id:test')
    assert dropboxsync.process_dropbox_file(client, meta, True, '/archive') == meta.path_display
    client.files_move_v2.assert_called_once_with('/incoming/a.torrent', '/archive/a.torrent')


def test_failed_submission_does_not_archive(monkeypatch):
    client = Mock()
    client.files_download.return_value = (None, SimpleNamespace(content=b'test torrent'))
    def fail(args):
        raise FileNotFoundError('transmission-remote')
    monkeypatch.setattr(dropboxsync, 'check_output', fail)
    meta = SimpleNamespace(path_display='/incoming/a.torrent', id='id:test')
    assert dropboxsync.process_dropbox_file(client, meta, True, '/archive') is None
    client.files_move_v2.assert_not_called()
