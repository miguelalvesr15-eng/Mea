import flet as ft
import json
import os
import random

def main(page: ft.Page):
    page.title = "Mea IA"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#12121a"
    page.padding = 15

    pasta_dados = os.getenv("FLET_APP_STORAGE_DATA", ".")
    arquivo_memoria = os.path.join(pasta_dados, "memoria_mea.json")

    conhecimento_base = {
        "saudacao": {
            "palavras": ["oi", "ola", "olá", "eae", "eai", "fala", "bom dia", "boa tarde", "boa noite"],
            "respostas": [
                "E aí! Tudo certo por aí?",
                "Opa! A Mea tá instalada e rodando liso no seu Tab A9+!",
                "Oi! Como tá o seu dia hoje?"
            ]
        },
        "nome": {
            "palavras": ["seu nome", "quem e voce", "quem é você", "se apresente", "mea"],
            "respostas": [
                "Eu sou a Mea! Seu aplicativo próprio de IA no Android.",
                "Prazer, sou a Mea! Agora com APK oficial no seu tablet."
            ]
        },
        "humor": {
            "palavras": ["piada", "engracado", "engraçado", "rir", "conta uma"],
            "respostas": [
                "Por que o livro de matemática se suicidou? Porque tinha muitos problemas!",
                "O que o zero disse para o oito? Belo cinto!",
                "Qual é o cúmulo da força? Dobrar a esquina!"
            ]
        },
        "tudo_bem": {
            "palavras": ["tudo bem", "como voce esta", "como você está", "td bem", "beleza"],
            "respostas": [
                "100% operacional aqui no Android! E você, como tá?",
                "Tô ótima! Pronta para conversar e aprender coisas novas."
            ]
        }
    }

    def carregar_memoria():
        if os.path.exists(arquivo_memoria):
            try:
                with open(arquivo_memoria, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return conhecimento_base

    def salvar_memoria(dados):
        with open(arquivo_memoria, "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=4)

    memoria_mea = carregar_memoria()
    estado = {"ensinando": None}

    def gerar_resposta(mensagem):
        msg = mensagem.lower().strip()
        melhor_categoria = None
        maior_pontuacao = 0

        for categoria, info in memoria_mea.items():
            pontos = sum(1 for palavra in info["palavras"] if palavra in msg)
            if pontos > maior_pontuacao:
                maior_pontuacao = pontos
                melhor_categoria = categoria

        if melhor_categoria:
            return random.choice(memoria_mea[melhor_categoria]["respostas"])
        return None

    lista_chat = ft.ListView(expand=True, spacing=10, auto_scroll=True)

    def adicionar_balao(texto, eh_usuario=False):
        alinhamento = ft.MainAxisAlignment.END if eh_usuario else ft.MainAxisAlignment.START
        cor_fundo = "#3b82f6" if eh_usuario else "#262636"
        nome_remetente = "Você" if eh_usuario else "Mea"

        balao = ft.Container(
            content=ft.Column(
                [
                    ft.Text(nome_remetente, size=11, weight=ft.FontWeight.BOLD, color="#93c5fd" if not eh_usuario else "#dbeafe"),
                    ft.Text(texto, size=15, color=ft.Colors.WHITE, selectable=True),
                ],
                spacing=3,
                tight=True,
            ),
            bgcolor=cor_fundo,
            padding=12,
            border_radius=14,
            width=280,
        )
        lista_chat.controls.append(ft.Row([balao], alignment=alinhamento))
        page.update()

    def enviar_click(e):
        texto = campo_texto.value.strip()
        if not texto:
            return

        campo_texto.value = ""
        adicionar_balao(texto, eh_usuario=True)

        if estado["ensinando"] is not None:
            if texto.lower() != "pular":
                nova_chave = f"aprendido_{len(memoria_mea) + 1}"
                palavras = [p.lower() for p in estado["ensinando"].split() if len(p) > 2] or [estado["ensinando"].lower()]
                memoria_mea[nova_chave] = {"palavras": palavras, "respostas": [texto]}
                salvar_memoria(memoria_mea)
                adicionar_balao("Anotado! Já aprendi e salvei na minha memória do tablet.")
            else:
                adicionar_balao("Beleza, pulei essa!")
            estado["ensinando"] = None
            return

        resposta = gerar_resposta(texto)
        if resposta:
            adicionar_balao(resposta)
        else:
            estado["ensinando"] = texto
            adicionar_balao("Ainda não sei responder isso! Digite o que eu devo responder (ou escreva 'pular'):")

    campo_texto = ft.TextField(
        hint_text="Fale com a Mea...",
        expand=True,
        border_radius=20,
        bgcolor="#1e1e2e",
        border_color="#3b82f6",
        on_submit=enviar_click,
    )

    botao_enviar = ft.IconButton(
        icon=ft.Icons.SEND_ROUNDED,
        icon_color=ft.Colors.WHITE,
        bgcolor="#3b82f6",
        on_click=enviar_click,
    )

    cabecalho = ft.Container(
        content=ft.Row(
            [
                ft.Icon(ft.Icons.SMART_TOY_ROUNDED, color="#60a5fa", size=28),
                ft.Text("MEA — Assistente IA", size=20, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
            ],
            spacing=10,
        ),
        padding=ft.padding.only(bottom=10),
    )

    page.add(
        cabecalho,
        lista_chat,
        ft.Row([campo_texto, botao_enviar], spacing=8),
    )

    adicionar_balao("Oi! Eu sou a Mea. Agora tenho meu próprio app no seu tablet! Manda mensagem aí.")

ft.run(main)
