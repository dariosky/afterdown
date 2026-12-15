import json
from afterdown.__main__ import AfterDown


def test_dry_run_does_not_move_or_delete(tmp_path):
    source = tmp_path / 'source'
    source.mkdir()
    target = tmp_path / 'target'
    file = source / 'example.txt'
    file.write_text('keep me')
    config = tmp_path / 'rules.json'
    known = tmp_path / 'known'
    config.write_text(json.dumps({
        'source': str(source), 'target': str(target), 'knownfiles': str(known),
        'rules': [{'match': 'example', 'action': 'delete'}],
    }))
    sorter = AfterDown(str(config), COMMIT=False, DEBUG=True)
    sorter.run()
    assert file.read_text() == 'keep me'
    assert not target.exists()
    assert not known.exists()
    assert sorter.counters['DELETE'] == 1
