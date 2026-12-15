# Test to populate the folder to monitor (using create_files_from_ls)
# run the rules and check the results
from __future__ import print_function

import os
import shutil

import pytest

from afterdown.__main__ import AfterDown
from afterdown.tests.playground.create_files_from_ls import LSCreator

TESTS_PATH = os.path.dirname(__file__)
PLAYGROUND_FOLDER = os.path.join(TESTS_PATH, "playground")

source_folder = None
target_folder = None


@pytest.fixture(scope='module')
def playground_folder(request, tmp_path_factory):
    global source_folder, target_folder
    previous_cwd = os.getcwd()
    sandbox = tmp_path_factory.mktemp('afterdown')
    shutil.copytree(PLAYGROUND_FOLDER, sandbox / 'fixtures')
    playground = str(sandbox / 'fixtures')

    ls_file = os.path.join(playground, "ls_file.txt")
    source_folder = os.path.join(playground, 'folder_to_monitor')
    print("Creating structure from %s" % ls_file)
    lc = LSCreator(
        ls_file=ls_file,
        destination_folder=source_folder,
    )
    lc.run()

    # now we run the program ...
    # we have the playground ready the rules file with source and target as relative path
    # so change the working path to the playground
    os.chdir(playground)
    config_file = 'rules.json'
    log_path = os.path.join(playground, "log.log")
    sorter = AfterDown(
        config_file=config_file,
        log_path=log_path,
        override_config={'kodi': None, 'mail': None},
        DEBUG=True,  # When debugging no mail are sent
    )
    sorter.run()

    target_folder = sorter.config["target"]

    # and after all the tests we can delete the target and source folders
    def destroy_fixtures():
        os.chdir(playground)
        print("Destroying Fixtures")
        shutil.rmtree(source_folder)
        shutil.rmtree(target_folder)
        sorter.file_logger.close()
        os.remove(log_path)

        os.chdir(previous_cwd)

    request.addfinalizer(destroy_fixtures)


def test_realworld_on_source(playground_folder):
    assert len(os.listdir(source_folder)) == 1, "Only one skipped file should remain on source."


def test_realworld(playground_folder):
    # we expect 4 file in the season Person of Interest, all of them containing 'person'
    poi_files = os.listdir(os.path.join(target_folder, 'Serie', 'Person of Interest', 'S04'))
    assert len(poi_files) == 4
    files = list(filter(lambda x: "person" in os.path.basename(x).lower(), poi_files))
    assert len(files) == 4
