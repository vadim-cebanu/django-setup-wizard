"""Fast unit tests for name validation and file backups (the full run is in smoke_test.sh)."""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import django_setup_wizard as wizard


def answer(function, *answers):
    """Call function with the given answers to its prompts; return (result, printed output)"""
    output = io.StringIO()
    with mock.patch('builtins.input', side_effect=answers), contextlib.redirect_stdout(output):
        result = function()
    return result, output.getvalue()


class ProjectNameTests(unittest.TestCase):
    def test_rejects_invalid_names(self):
        for name in ('class', 'import', 'None', 'api', 'django', 'my-project', '1project'):
            with self.subTest(name=name):
                result, output = answer(wizard.get_project_name, name, 'myproject')
                self.assertEqual(result, 'myproject')
                self.assertIn('⚠', output)


class AppNameTests(unittest.TestCase):
    def create_apps(self, *names):
        """Return the app names that the wizard passed on to startapp"""
        with tempfile.TemporaryDirectory() as folder, \
                mock.patch.object(wizard, 'run_command') as run, \
                mock.patch.object(wizard, 'add_app_to_settings', return_value=True):
            answer(lambda: wizard.create_additional_apps(folder, folder, 'demo'), 'y', *names, '')
        return [call.args[0][-1] for call in run.call_args_list]

    def test_rejects_names_of_installed_django_apps(self):
        names = ('admin', 'auth', 'contenttypes', 'sessions', 'messages', 'staticfiles')
        self.assertEqual(self.create_apps(*names, 'shop'), ['shop'])

    def test_rejects_keywords_reserved_names_and_project_name(self):
        self.assertEqual(self.create_apps('class', 'import', 'api', 'demo', 'shop'), ['shop'])


class BackupTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def test_generated_files_never_destroy_existing_ones(self):
        names = ('.env', '.env.example', '.gitignore', 'README.md', 'requirements.txt',
                 'Dockerfile', 'docker-compose.yml', '.dockerignore')
        for name in names:
            (self.folder / name).write_text(f'my {name}', encoding='utf-8')

        def generate():
            wizard.create_env_file(self.folder, 'demo')
            wizard.create_gitignore(self.folder)
            wizard.create_readme(self.folder, 'demo')
            with mock.patch.object(wizard, 'run_command', return_value=mock.Mock(stdout='django\n')):
                wizard.create_requirements_txt(self.folder, self.folder)
            wizard.create_dockerfile(self.folder)
            wizard.create_docker_compose(self.folder, 'demo')
            wizard.create_dockerignore(self.folder)

        _, output = answer(generate)
        for name in names:
            with self.subTest(name=name):
                self.assertNotEqual((self.folder / name).read_text(encoding='utf-8'), f'my {name}')
                backup = self.folder / f'{name}.bak'
                self.assertTrue(backup.exists(), f'{name} was overwritten without a backup')
                self.assertEqual(backup.read_text(encoding='utf-8'), f'my {name}')
                self.assertIn(f'{name}.bak', output)

    def test_second_backup_keeps_the_first(self):
        target = self.folder / 'README.md'
        for text in ('first', 'second', 'third'):
            answer(lambda: wizard.write_file(target, text))
        self.assertEqual((self.folder / 'README.md.bak').read_text(encoding='utf-8'), 'first')
        self.assertEqual((self.folder / 'README.md.bak1').read_text(encoding='utf-8'), 'second')
        self.assertEqual(target.read_text(encoding='utf-8'), 'third')

    def test_no_backup_for_new_or_unchanged_files(self):
        target = self.folder / 'README.md'
        for _ in range(2):
            answer(lambda: wizard.write_file(target, 'same'))
        self.assertEqual([p.name for p in self.folder.iterdir()], ['README.md'])

    def test_env_backups_are_ignored_by_git_and_docker(self):
        answer(lambda: (wizard.create_gitignore(self.folder), wizard.create_dockerignore(self.folder)))
        for name in ('.gitignore', '.dockerignore'):
            self.assertIn('.env.bak*', (self.folder / name).read_text(encoding='utf-8').splitlines())


if __name__ == '__main__':
    unittest.main()
