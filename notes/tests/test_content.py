from notes.forms import NoteForm
from notes.tests.base import BaseTestCase
from notes.models import Note


class TestContent(BaseTestCase):
    """Тестирование контекста, передаваемого в шаблоны."""

    def test_notes_list_for_author_contains_only_author_notes(self):
        """В список заметок на странице попадают  заметки автора."""
        self.login_author()
        response = self.client.get(self.list_url)
        self.assertIn('object_list', response.context)
        object_list = response.context['object_list']
        author_notes_count = Note.objects.filter(author=self.author).count()
        self.assertEqual(object_list.count(), author_notes_count)
        for note in object_list:
            self.assertEqual(note.author, self.author)
        self.assertIn(self.author_notes[0], object_list)

    def test_notes_list_for_reader_contains_only_reader_note(self):
        """Для другого пользователя список содержит только его заметки."""
        self.login_reader()
        response = self.client.get(self.list_url)
        object_list = response.context['object_list']
        self.assertEqual(object_list.count(), 1)
        self.assertEqual(object_list[0], self.reader_note)
        self.assertNotIn(self.author_notes[0], object_list)

    def test_create_page_contains_form(self):
        """На страницу создания заметки передается форма."""
        self.login_author()
        response = self.client.get(self.add_url)
        self.assertIn('form', response.context)
        form = response.context['form']
        self.assertIsInstance(form, NoteForm)

    def test_edit_page_contains_form(self):
        """На страницу редактирования заметки передается форма."""
        self.login_author()
        response = self.client.get(self.author_note_edit_url)
        self.assertIn('form', response.context)
        form = response.context['form']
        self.assertIsInstance(form, NoteForm)
        self.assertEqual(form.instance, self.author_notes[0])
