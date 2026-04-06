from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from notes.models import Note

User = get_user_model()


class BaseTestCase(TestCase):
    """Базовый класс для тестов приложения Notes."""

    AUTHOR_NOTES_COUNT = 3

    @classmethod
    def setUpTestData(cls):
        """Создаём пользователей и заметки для всех тестов."""
        cls.author = User.objects.create(username='Автор')
        cls.reader = User.objects.create(username='Читатель')
        cls.note = Note.objects.create(
            title='Заголовок',
            text='Текст',
            slug='test-note',
            author=cls.author,
        )
        cls.author_notes = []
        for note_index in range(cls.AUTHOR_NOTES_COUNT):
            note = Note.objects.create(
                title=f'Заметка автора {note_index}',
                text='Текст',
                slug=f'author-note-{note_index}',
                author=cls.author,
            )
            cls.author_notes.append(note)
        cls.reader_note = Note.objects.create(
            title='Заметка читателя',
            text='Текст',
            slug='reader-note',
            author=cls.reader,
        )
        cls.home_url = reverse('notes:home')
        cls.list_url = reverse('notes:list')
        cls.add_url = reverse('notes:add')
        cls.success_url = reverse('notes:success')
        cls.login_url = reverse('users:login')
        cls.signup_url = reverse('users:signup')
        cls.logout_url = reverse('users:logout')
        cls.note_detail_url = reverse('notes:detail', args=[cls.note.slug])
        cls.note_edit_url = reverse('notes:edit', args=[cls.note.slug])
        cls.note_delete_url = reverse('notes:delete', args=[cls.note.slug])
        cls.author_note_detail_url = reverse(
            'notes:detail', args=[cls.author_notes[0].slug]
        )
        cls.author_note_edit_url = reverse(
            'notes:edit', args=[cls.author_notes[0].slug]
        )
        cls.author_note_delete_url = reverse(
            'notes:delete', args=[cls.author_notes[0].slug]
        )
        cls.reader_note_detail_url = reverse(
            'notes:detail', args=[cls.reader_note.slug]
        )
        cls.reader_note_edit_url = reverse(
            'notes:edit', args=[cls.reader_note.slug]
        )
        cls.reader_note_delete_url = reverse(
            'notes:delete', args=[cls.reader_note.slug]
        )

    def login_author(self):
        self.client.force_login(self.author)

    def login_reader(self):
        self.client.force_login(self.reader)

    def logout(self):
        self.client.logout()
