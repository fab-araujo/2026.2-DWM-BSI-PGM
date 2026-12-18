from unittest.mock import patch

from django.core import mail
from django.test import override_settings

from pedidos import servicos
from pedidos.models import Pedido

from .tests import BaseDeTeste

SEM_EXECUTOR = {"default": {"BACKEND": "django.tasks.backends.dummy.DummyBackend"}}


class ConfirmacaoPorEmailTests(BaseDeTeste):
    def fazer_pedido(self, **extra):
        carrinho = {str(self.jambu.pk): "3"}
        with self.captureOnCommitCallbacks(execute=True):
            return servicos.criar_pedido(carrinho, {**self.dados, **extra})

    def test_com_email_sai_uma_mensagem(self):
        pedido = self.fazer_pedido(email="ana@exemplo.com")
        self.assertEqual(len(mail.outbox), 1)
        mensagem = mail.outbox[0]
        self.assertEqual(mensagem.to, ["ana@exemplo.com"])
        self.assertIn(str(pedido.codigo)[:8], mensagem.subject)
        self.assertIn("Jambu", mensagem.body)

    def test_sem_email_nao_sai_nada(self):
        self.fazer_pedido()
        self.assertEqual(len(mail.outbox), 0)

    def test_so_depois_do_commit(self):
        # sem executar as funções do on_commit, a mensagem ainda não saiu
        servicos.criar_pedido({str(self.jambu.pk): "3"}, {**self.dados, "email": "ana@exemplo.com"})
        self.assertEqual(len(mail.outbox), 0)

    @override_settings(TASKS=SEM_EXECUTOR)
    def test_sem_executor_o_pedido_existe_e_nada_sai(self):
        self.fazer_pedido(email="ana@exemplo.com")
        self.assertEqual(Pedido.objects.count(), 1)
        self.assertEqual(len(mail.outbox), 0)

    def test_falha_no_envio_nao_derruba_o_pedido(self):
        with patch("pedidos.tarefas.send_mail", side_effect=RuntimeError("smtp fora")):
            with self.assertLogs("django.tasks", level="DEBUG"):
                self.fazer_pedido(email="ana@exemplo.com")
        self.assertEqual(Pedido.objects.count(), 1)
