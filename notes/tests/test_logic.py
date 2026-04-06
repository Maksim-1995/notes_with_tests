from http import HTTPStatus

from notes.models import Note
from notes.tests.base import BaseTestCase
from pytils.translit import slugify

# Максимальная длина slug (автоматически из модели)
MAX_SLUG_LENGTH = Note._meta.get_field('slug').max_length


class TestLogic(BaseTestCase):
    """Тестирование бизнес-логики приложения Notes."""

    def test_authorized_user_can_create_note(self):
        """Авторизованный пользователь может создать заметку."""
        self.login_author()
        form_data = {
            'title': 'Новая заметка',
            'text': 'Текст новой заметки',
            'slug': 'new-note',
        }
        notes_before = Note.objects.count()
        response = self.client.post(self.add_url, data=form_data)
        self.assertRedirects(response, self.success_url)
        self.assertEqual(Note.objects.count(), notes_before + 1)
        new_note = Note.objects.get(slug=form_data['slug'])
        self.assertEqual(new_note.title, form_data['title'])
        self.assertEqual(new_note.text, form_data['text'])
        self.assertEqual(new_note.author, self.author)

    def test_anonymous_user_cannot_create_note(self):
        """Анонимный пользователь не может создать заметку."""
        form_data = {
            'title': 'Новая заметка',
            'text': 'Текст новой заметки',
            'slug': 'new-note',
        }
        notes_before = Note.objects.count()
        response = self.client.post(self.add_url, data=form_data)
        redirect_url = f'{self.login_url}?next={self.add_url}'
        self.assertRedirects(response, redirect_url)
        self.assertEqual(Note.objects.count(), notes_before)

    def test_unique_slug(self):
        """Нельзя создать две заметки с одинаковым slug."""
        self.login_author()
        form_data = {
            'title': 'Другая заметка',
            'text': 'Текст',
            'slug': self.note.slug,
        }
        response = self.client.post(self.add_url, data=form_data)
        self.assertEqual(response.status_code, HTTPStatus.OK)
        self.assertIn('form', response.context)
        form = response.context['form']
        self.assertTrue(form.errors)
        self.assertIn('slug', form.errors)
        self.assertEqual(Note.objects.filter(slug=self.note.slug).count(), 1)

    def test_auto_slug_generation(self):
        """Если slug не заполнен, он формируется автоматически из заголовка."""
        self.login_author()
        form_data = {
            'title': 'Заметка с автоматическим slug',
            'text': 'Текст',
            'slug': '',
        }
        response = self.client.post(self.add_url, data=form_data)
        self.assertRedirects(response, self.success_url)
        expected_slug = slugify(form_data['title'])[:MAX_SLUG_LENGTH]
        new_note = Note.objects.get(slug=expected_slug)
        title = form_data['title']
        self.assertEqual(new_note.title, title)
        self.assertEqual(new_note.slug, expected_slug)

    def test_author_can_edit_note(self):
        """Автор может редактировать свою заметку."""
        self.login_author()
        new_data = {
            'title': 'Обновленный заголовок',
            'text': 'Обновленный текст',
            'slug': 'updated-slug',
        }
        response = self.client.post(self.note_edit_url, data=new_data)
        self.assertRedirects(response, self.success_url)
        updated_note = Note.objects.get(id=self.note.id)
        self.assertEqual(updated_note.title, new_data['title'])
        self.assertEqual(updated_note.text, new_data['text'])
        self.assertEqual(updated_note.slug, new_data['slug'])

    def test_another_user_cannot_edit_note(self):
        """Другой пользователь не может редактировать чужую заметку."""
        self.login_reader()
        original_title = self.note.title
        original_text = self.note.text
        original_slug = self.note.slug
        new_data = {
            'title': 'Попытка взлома',
            'text': 'Чужой текст',
            'slug': 'hacked-slug',
        }
        response = self.client.post(self.note_edit_url, data=new_data)
        self.assertEqual(response.status_code, HTTPStatus.NOT_FOUND)
        unchanged_note = Note.objects.get(id=self.note.id)
        self.assertEqual(unchanged_note.title, original_title)
        self.assertEqual(unchanged_note.text, original_text)
        self.assertEqual(unchanged_note.slug, original_slug)

    def test_author_can_delete_note(self):
        """Автор может удалить свою заметку."""
        self.login_author()
        notes_before = Note.objects.count()
        response = self.client.post(self.note_delete_url)
        self.assertRedirects(response, self.success_url)
        self.assertEqual(Note.objects.count(), notes_before - 1)
        self.assertFalse(Note.objects.filter(id=self.note.id).exists())

    def test_another_user_cannot_delete_note(self):
        """Другой пользователь не может удалить чужую заметку."""
        self.login_reader()
        note_id = self.note.id
        original_title = self.note.title
        original_text = self.note.text
        original_slug = self.note.slug
        notes_before = Note.objects.count()
        response = self.client.post(self.note_delete_url)
        self.assertEqual(response.status_code, HTTPStatus.NOT_FOUND)
        self.assertEqual(Note.objects.count(), notes_before)
        unchanged_note = Note.objects.get(id=note_id)
        self.assertEqual(unchanged_note.title, original_title)
        self.assertEqual(unchanged_note.text, original_text)
        self.assertEqual(unchanged_note.slug, original_slug)
