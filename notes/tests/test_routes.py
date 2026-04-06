from http import HTTPStatus

from django.contrib.auth import get_user_model
from notes.tests.base import BaseTestCase

User = get_user_model()


class TestRoutes(BaseTestCase):
    """Тестирование доступности маршрутов приложения Notes."""

    def test_redirects_for_anonymous(self):
        """
        Проверяет перенаправления анонимного пользователя.

        Главная, логин и регистрация доступны без редиректа.
        Остальные страницы перенаправляют на логин.
        """
        self.logout()
        public_urls = (
            self.home_url,
            self.login_url,
            self.signup_url,
            self.logout_url,
        )
        for url in public_urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                if url == self.logout_url:
                    self.assertEqual(
                        response.status_code, HTTPStatus.METHOD_NOT_ALLOWED
                    )
                else:
                    self.assertEqual(response.status_code, HTTPStatus.OK)
        protected_urls = (
            self.list_url,
            self.success_url,
            self.add_url,
        )
        for url in protected_urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                expected_redirect = f'{self.login_url}?next={url}'
                self.assertRedirects(response, expected_redirect)
        slug_urls = (
            self.note_detail_url,
            self.note_edit_url,
            self.note_delete_url,
        )
        for url in slug_urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                expected_redirect = f'{self.login_url}?next={url}'
                self.assertRedirects(response, expected_redirect)

    def test_pages_availability_for_auth_users(self):
        """Проверяет доступность страниц для авторизованных пользователей."""
        users = (
            ('author', self.login_author),
            ('reader', self.login_reader),
        )
        common_urls = (
            self.home_url,
            self.login_url,
            self.signup_url,
            self.logout_url,
            self.list_url,
            self.success_url,
            self.add_url,
        )
        author_slug_urls = (
            self.note_detail_url,
            self.note_edit_url,
            self.note_delete_url,
        )
        for user_label, login_method in users:
            login_method()
            for url in common_urls:
                with self.subTest(user=user_label, url=url):
                    response = self.client.get(url)
                    if url == self.logout_url:
                        self.assertEqual(
                            response.status_code, HTTPStatus.METHOD_NOT_ALLOWED
                        )
                    else:
                        self.assertEqual(response.status_code, HTTPStatus.OK)
            for url in author_slug_urls:
                with self.subTest(user=user_label, url=url):
                    response = self.client.get(url)
                    if user_label == 'author':
                        self.assertEqual(response.status_code, HTTPStatus.OK)
                    else:
                        self.assertEqual(
                            response.status_code, HTTPStatus.NOT_FOUND
                        )
