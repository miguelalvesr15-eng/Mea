import flet as ft
import json
import os
import random
import re

def main(page: ft.Page):
    page.title = "Mea IA"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#12121a"
    page.padding = 15

    pasta_dados = os.getenv("FLET_APP_STORAGE_DATA", ".")
    arquivo_cerebro = os.path.join(pasta_dados, "cerebro_mea_v2.json")

    frases_iniciais = [
        "Oi tudo bem por aí hoje",
        "E aí eu sou a Mea sua inteligência artificial criada do zero",
        "Hoje o dia está ótimo para conversar e aprender palavras novas",
        "Eu gosto de pensar e montar minhas próprias frases no seu tablet",
        "Quanto mais você conversa comigo mais inteligente eu fico",
        "Opa a Mea está na área pronta para trocar ideia sobre qualquer coisa",
        "Estou aprendendo cada palavra que você digita aqui no chat",
        "A tecnologia é incrível quando a gente cria nossas próprias coisas"
    ]

    def limpar_palavras(texto):
        texto_limpo = re.sub(r"[^\w\sáéíóúâêîôûãõçÁÉÍÓÚÂÊÎÔÛÃÕÇ]", "", texto.lower())
        return texto_limpo.split()

    def carregar_cerebro():
        if os.path.exists(arquivo_cerebro):
            try:
                with open(arquivo_cerebro, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return {"conexoes": {}, "inicios": []}

    def salvar_cerebro(dados):
        try:
            with open(arquivo_cerebro, "w", encoding="utf-8") as f:
                json.dump(dados, f, ensure_ascii=False, indent=4)
        except Exception:
            pass

    cerebro = carregar_cerebro()

    def treinar_frase(frase):
        palavras = limpar_palavras(frase)
        if not palavras:
            return

        if palavras[0] not in cerebro["inicios"]:
            cerebro["inicios"].append(palavras[0])

        for i in range(len(palavras) - 1):
            atual = palavras[i]
            proxima = palavras[i + 1]
            if atual not in cerebro["conexoes"]:
                cerebro["conexoes"][atual] = []
            cerebro["conexoes"][atual].append(proxima)

        ultima = palavras[-1]
        if ultima not in cerebro["conexoes"]:
            cerebro["conexoes"][ultima] = []
        cerebro["conexoes"][ultima].append("<FIM>")

    if not cerebro["inicios"]:
        for f in frases_iniciais:
            treinar_frase(f)
        salvar_cerebro(cerebro)

    def inventar_frase(mensagem_usuario):
        palavras_usuario = [p for p in limpar_palavras(mensagem_usuario) if len(p) > 2]
        candidatas = [p for p in palavras_usuario if p in cerebro["conexoes"] and cerebro["conexoes"][p] != ["<FIM>"]]

        if candidatas:
            palavra_atual = random.choice(candidatas)
        elif cerebro["inicios"]:
            palavra_atual = random.choice(cerebro["inicios"])
        else:
            return None

        frase_gerada = [palavra_atual.capitalize()]

        for _ in range(14):
            opcoes = cerebro["conexoes"].get(palavra_atual, [])
            if not opcoes:
                break
            proxima = random.choice(opcoes)
            if proxima == "<FIM>":
                if len(frase_gerada) >= 3:
                    break
                outras = [o for o in opcoes if o != "<FIM>"]
                if not outras:
                    break
                proxima = random.choice(outras)

            frase_gerada.append(proxima)
            palavra_atual = proxima

        resultado = " ".join(frase_gerada)
        if not resultado.endswith(("!", "?", ".")):
            resultado += "."
        return resultado

    lista_chat = ft.ListView(expand=True, spacing=10, auto_scroll=True)

    def adicionar_balao(texto, eh_usuario=False):
        alinhamento = ft.MainAxisAlignment.END if eh_usuario else ft.MainAxisAlignment.START
        cor_fundo = "#3b82f6" if eh_usuario else "#262636"
        nome_remetente = "Você" if eh_usuario else "Mea"

        balao = ft.Container(
            content=ft.Column(
                [
                    ft.Text(
                        nome_remetente,
                        size=11,
                        weight=ft.FontWeight.BOLD,
                        color="#dbeafe" if eh_usuario else "#93c5fd",
                    ),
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

        if texto.lower().startswith("ensinar:"):
            frase_nova = texto[8:].strip()
            treinar_frase(frase_nova)
            salvar_cerebro(cerebro)
            adicionar_balao("Aprendi essas palavras novas! Já misturei no meu vocabulário.")
            return

        palavras_msg = [p for p in limpar_palavras(texto) if len(p) > 2]
        conhece_alguma = any(p in cerebro["conexoes"] for p in palavras_msg)

        treinar_frase(texto)
        salvar_cerebro(cerebro)

        if not conhece_alguma and palavras_msg:
            adicionar_balao(
                f"Ainda conheço pouco sobre '{palavras_msg[0]}', mas já salvei suas palavras! Me manda mais uma frase sobre isso para eu aprender a combinar."
            )
            return

        resposta = inventar_frase(texto)
        if resposta:
            adicionar_balao(resposta)
        else:
            adicionar_balao("Me ensina mais frases para eu expandir meu vocabulário!")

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
        padding=10,
    )

    page.add(
        cabecalho,
        lista_chat,
        ft.Row([campo_texto, botao_enviar], spacing=8),
    )

    adicionar_balao("Oi! Eu sou a Mea. Agora tenho meu próprio app no seu tablet e crio minhas próprias frases! Manda mensagem aí.")

ft.run(main)
