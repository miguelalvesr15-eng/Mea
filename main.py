import flet as ft
import json
import os
import random
import re
import unicodedata

PALAVRAS_IGNORADAS = {
    "o", "a", "os", "as", "um", "uma", "uns", "umas",
    "e", "de", "da", "do", "das", "dos",
    "em", "no", "na", "nos", "nas", "para", "pra", "por",
    "que", "quem", "qual", "quais", "com", "se", "eu", "voce"
}


def main(page: ft.Page):
    page.title = "Mea IA"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#12121a"
    page.padding = 15

    pasta_dados = os.getenv("FLET_APP_STORAGE_DATA", ".")
    arquivo_cerebro = os.path.join(pasta_dados, "cerebro_mea_v2.json")
    arquivo_treino_txt = os.path.join(pasta_dados, "treino_mea.txt")
    arquivo_treino_json = os.path.join(pasta_dados, "treino_mea.json")

    frases_iniciais = [
        "Oi tudo bem por aí hoje",
        "Eu sou a Mea uma IA básica feita do zero no seu tablet",
        "Cada frase nova ajuda a organizar melhor o meu vocabulário",
        "Gosto de conversar com você e aprender aos poucos",
    ]

    def normalizar_texto(texto):
        sem_acento = unicodedata.normalize("NFKD", texto.lower())
        sem_acento = "".join(c for c in sem_acento if not unicodedata.combining(c))
        sem_pontuacao = re.sub(r"[^\w\s]", " ", sem_acento)
        return re.sub(r"\s+", " ", sem_pontuacao).strip()

    def limpar_palavras(texto):
        norm = normalizar_texto(texto)
        return norm.split() if norm else []

    def palavras_relevantes(texto):
        return [
            p for p in limpar_palavras(texto)
            if len(p) > 1 and p not in PALAVRAS_IGNORADAS
        ]

    def carregar_cerebro():
        base = {
            "conexoes": {},
            "duplas": {},
            "inicios": [],
            "respostas_diretas": {},
            "sinonimos": {},
        }
        if os.path.exists(arquivo_cerebro):
            try:
                with open(arquivo_cerebro, "r", encoding="utf-8") as f:
                    dados = json.load(f)
                    for chave, valor in base.items():
                        if chave not in dados:
                            dados[chave] = valor
                    return dados
            except Exception:
                pass
        return base

    def salvar_cerebro(dados):
        try:
            with open(arquivo_cerebro, "w", encoding="utf-8") as f:
                json.dump(dados, f, ensure_ascii=False, indent=4)
        except Exception:
            pass

    cerebro = carregar_cerebro()

    def treinar_frase(frase):
        palavras = limpar_palavras(frase)
        if len(palavras) < 2:
            return

        if palavras[0] not in cerebro["inicios"]:
            cerebro["inicios"].append(palavras[0])

        for i in range(len(palavras) - 1):
            atual = palavras[i]
            proxima = palavras[i + 1]
            cerebro["conexoes"].setdefault(atual, [])
            if len(cerebro["conexoes"][atual]) < 25:
                cerebro["conexoes"][atual].append(proxima)

        ultima = palavras[-1]
        cerebro["conexoes"].setdefault(ultima, [])
        if "<FIM>" not in cerebro["conexoes"][ultima]:
            cerebro["conexoes"][ultima].append("<FIM>")

        for i in range(len(palavras) - 2):
            dupla = f"{palavras[i]} {palavras[i + 1]}"
            proxima = palavras[i + 2]
            cerebro["duplas"].setdefault(dupla, [])
            if len(cerebro["duplas"][dupla]) < 20:
                cerebro["duplas"][dupla].append(proxima)

        ultima_dupla = f"{palavras[-2]} {palavras[-1]}"
        cerebro["duplas"].setdefault(ultima_dupla, [])
        if "<FIM>" not in cerebro["duplas"][ultima_dupla]:
            cerebro["duplas"][ultima_dupla].append("<FIM>")

    def ensinar_par(gatilho, resposta):
        chave = normalizar_texto(gatilho)
        resp_limpa = resposta.strip()
        if not chave or not resp_limpa:
            return False
        cerebro["respostas_diretas"].setdefault(chave, [])
        if resp_limpa not in cerebro["respostas_diretas"][chave]:
            cerebro["respostas_diretas"][chave].append(resp_limpa)
        treinar_frase(resp_limpa)
        return True

    def registrar_sinonimo(p1, p2):
        a = normalizar_texto(p1)
        b = normalizar_texto(p2)
        if not a or not b or a == b:
            return False
        cerebro["sinonimos"].setdefault(a, [])
        cerebro["sinonimos"].setdefault(b, [])
        if b not in cerebro["sinonimos"][a]:
            cerebro["sinonimos"][a].append(b)
        if a not in cerebro["sinonimos"][b]:
            cerebro["sinonimos"][b].append(a)
        return True

    def expandir_com_sinonimos(palavras):
        expandidas = set(palavras)
        for p in palavras:
            for sin in cerebro["sinonimos"].get(p, []):
                expandidas.add(sin)
        return expandidas

    def processar_linha_comando(linha):
        linha = linha.strip()
        if not linha or linha.startswith("#"):
            return None

        if linha.lower().startswith("aprender:") and "|" in linha:
            gatilho, resposta = linha[9:].split("|", 1)
            if ensinar_par(gatilho, resposta):
                return f"Entendi! Para '{gatilho.strip()}', posso responder: '{resposta.strip()}'."
            return "Use assim: aprender: pergunta | resposta"

        if linha.lower().startswith("sinonimo:") and "=" in linha:
            p1, p2 = linha[9:].split("=", 1)
            if registrar_sinonimo(p1, p2):
                return f"Ligação criada entre '{p1.strip()}' e '{p2.strip()}' para eu entender mais fácil!"
            return "Use assim: sinonimo: palavra1 = palavra2"

        if linha.lower().startswith("ensinar:"):
            frase_nova = linha[8:].strip()
            if frase_nova:
                treinar_frase(frase_nova)
                return "Guardei essa frase no meu vocabulário!"
            return "Escreva uma frase depois de 'ensinar:'."

        return None

    def importar_treino_json():
        if not os.path.exists(arquivo_treino_json):
            return 0
        contagem = 0
        try:
            with open(arquivo_treino_json, "r", encoding="utf-8") as f:
                dados = json.load(f)
            for item in dados.get("respostas", []):
                if ensinar_par(item.get("pergunta", ""), item.get("resposta", "")):
                    contagem += 1
            for frase in dados.get("frases", []):
                if limpar_palavras(frase):
                    treinar_frase(frase)
                    contagem += 1
            for par in dados.get("sinonimos", []):
                if len(par) == 2 and registrar_sinonimo(par[0], par[1]):
                    contagem += 1
        except Exception:
            pass
        return contagem

    def carregar_arquivos_treino():
        criou_modelo = False
        if not os.path.exists(arquivo_treino_txt):
            with open(arquivo_treino_txt, "w", encoding="utf-8") as f:
                f.write(
                    "# Linhas de treino da Mea\n"
                    "aprender: o que e pato | O pato e uma ave que gosta de agua, tem bico e faz qua.\n"
                    "sinonimo: pato = marreco\n"
                    "ensinar: O pato nada na lagoa e descansa perto da agua.\n"
                )
            criou_modelo = True

        total = 0
        with open(arquivo_treino_txt, "r", encoding="utf-8") as f:
            for linha in f:
                msg = processar_linha_comando(linha)
                if msg and (msg.startswith("Entendi!") or msg.startswith("Ligação") or msg.startswith("Guardei")):
                    total += 1

        total += importar_treino_json()
        salvar_cerebro(cerebro)

        if criou_modelo and total <= 3:
            return (
                f"Criei '{arquivo_treino_txt}' na pasta de dados e carreguei {total} item(ns). "
                "Quando quiser treinar coisas novas sem mexer no código, atualize o arquivo ou seu script Python e digite 'carregar'!"
            )
        return f"Pronto! Sincronizei {total} item(ns) de treino no cérebro da Mea."

    if not cerebro["inicios"]:
        for f in frases_iniciais:
            treinar_frase(f)
        salvar_cerebro(cerebro)

    def buscar_resposta_direta(mensagem_usuario):
        chave_msg = normalizar_texto(mensagem_usuario)
        if not chave_msg:
            return None

        if chave_msg in cerebro["respostas_diretas"]:
            return random.choice(cerebro["respostas_diretas"][chave_msg])

        termos_msg = expandir_com_sinonimos(set(palavras_relevantes(mensagem_usuario)))
        if not termos_msg:
            return None

        melhor_chave = None
        melhor_pontuacao = 0.0

        for gatilho, respostas in cerebro["respostas_diretas"].items():
            if not respostas:
                continue
            termos_gatilho = expandir_com_sinonimos(set(palavras_relevantes(gatilho)))
            if not termos_gatilho:
                continue

            comuns = len(termos_msg & termos_gatilho)
            if comuns == 0:
                continue

            pontuacao = comuns / max(len(termos_msg), len(termos_gatilho))
            if pontuacao > melhor_pontuacao and pontuacao >= 0.45:
                melhor_pontuacao = pontuacao
                melhor_chave = gatilho

        if melhor_chave:
            return random.choice(cerebro["respostas_diretas"][melhor_chave])
        return None

    def inventar_frase(mensagem_usuario):
        candidatas = [
            p for p in expandir_com_sinonimos(palavras_relevantes(mensagem_usuario))
            if p in cerebro["conexoes"] and cerebro["conexoes"][p] != ["<FIM>"]
        ]

        if candidatas:
            palavra_atual = random.choice(candidatas)
        elif cerebro["inicios"]:
            palavra_atual = random.choice(cerebro["inicios"])
        else:
            return None

        frase_gerada = [palavra_atual.capitalize()]

        for _ in range(10):
            proxima = None

            if len(frase_gerada) >= 2:
                dupla_atual = f"{normalizar_texto(frase_gerada[-2])} {normalizar_texto(frase_gerada[-1])}"
                opcoes_dupla = cerebro["duplas"].get(dupla_atual, [])
                validas_dupla = [o for o in opcoes_dupla if o != "<FIM>"]
                if validas_dupla and (len(frase_gerada) < 6 or "<FIM>" not in opcoes_dupla):
                    proxima = random.choice(validas_dupla)
                elif "<FIM>" in opcoes_dupla and len(frase_gerada) >= 3:
                    break

            if not proxima:
                opcoes = cerebro["conexoes"].get(normalizar_texto(palavra_atual), [])
                validas = [o for o in opcoes if o != "<FIM>"]
                if not validas:
                    break
                if "<FIM>" in opcoes and len(frase_gerada) >= 3 and random.random() < 0.4:
                    break
                proxima = random.choice(validas)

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

        if texto.lower() in ("carregar", "sincronizar"):
            adicionar_balao(carregar_arquivos_treino())
            return

        if texto.lower().startswith(("aprender:", "ensinar:", "sinonimo:")):
            resposta_cmd = processar_linha_comando(texto)
            salvar_cerebro(cerebro)
            adicionar_balao(resposta_cmd or "Comando não reconhecido.")
            return

        resposta_direta = buscar_resposta_direta(texto)
        if resposta_direta:
            adicionar_balao(resposta_direta)
            return

        resposta = inventar_frase(texto)
        if resposta:
            adicionar_balao(resposta)
        else:
            adicionar_balao("Use 'aprender: pergunta | resposta', 'ensinar: frase' ou 'carregar'!")

    campo_texto = ft.TextField(
        hint_text="Fale com a Mea ou use aprender: / ensinar: / sinonimo: / carregar",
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
                ft.Text(
                    "MEA — Assistente IA",
                    size=20,
                    weight=ft.FontWeight.BOLD,
                    color=ft.Colors.WHITE,
                ),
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

    adicionar_balao(
        "Oi! Mea atualizada: agora ignoro acentos, entendo sinonimo: e leio treino_mea.txt ou treino_mea.json quando você digita 'carregar'!"
    )


ft.app(target=main)
