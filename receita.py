import csv
import html
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
from rich.prompt import Prompt

from conexao import conectar


DIFICULDADES = ["facil", "medio", "dificil"]


def buscar_categorias():
    try:
        with conectar() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT id, nome FROM categorias ORDER BY nome")
                return cursor.fetchall()
    except Exception as erro:
        print(f"Erro ao buscar categorias: {erro}")
        return []


def escolher_categoria():
    categorias = buscar_categorias()

    if not categorias:
        print("Cadastre uma categoria antes de cadastrar receitas.")
        return None

    print("\n===== CATEGORIAS DISPONIVEIS =====")
    for categoria in categorias:
        print(f"{categoria[0]} - {categoria[1]}")

    escolhas = [str(categoria[0]) for categoria in categorias]
    categoria_id = Prompt.ask("Escolha o ID da categoria", choices=escolhas)
    return int(categoria_id)


def cadastrar_receita():
    categoria_id = escolher_categoria()
    if categoria_id is None:
        return

    nome = input("Nome da receita: ").strip()

    try:
        tempo_preparo = int(input("Tempo de preparo em minutos: "))
        porcoes = int(input("Quantidade de porcoes: "))
    except ValueError:
        print("Tempo de preparo e porcoes devem ser numeros inteiros.")
        return

    dificuldade = Prompt.ask(
        "Dificuldade",
        choices=DIFICULDADES,
        default="facil",
    )

    if not nome:
        print("O nome da receita e obrigatorio.")
        return

    try:
        with conectar() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO receitas
                        (nome, tempo_preparo, porcoes, dificuldade, categoria_id)
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (nome, tempo_preparo, porcoes, dificuldade, categoria_id),
                )

        print("Receita cadastrada com sucesso.")
    except Exception as erro:
        print(f"Erro ao cadastrar receita: {erro}")


def listar_receitas():
    try:
        with conectar() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT
                        r.id,
                        r.nome,
                        r.tempo_preparo,
                        r.porcoes,
                        r.dificuldade,
                        c.nome AS categoria
                    FROM receitas r
                    LEFT JOIN categorias c ON c.id = r.categoria_id
                    ORDER BY r.id
                    """
                )
                receitas = cursor.fetchall()

        if not receitas:
            print("Nenhuma receita cadastrada.")
            return []

        print("\n===== LISTA DE RECEITAS =====")
        for receita in receitas:
            print(
                f"ID: {receita[0]} | Nome: {receita[1]} | "
                f"Tempo: {receita[2]} min | Porcoes: {receita[3]} | "
                f"Dificuldade: {receita[4]} | Categoria: {receita[5]}"
            )

        return receitas
    except Exception as erro:
        print(f"Erro ao listar receitas: {erro}")
        return []


def alterar_receita():
    receitas = listar_receitas()
    if not receitas:
        return

    try:
        receita_id = int(input("ID da receita que deseja alterar: "))
    except ValueError:
        print("ID invalido.")
        return

    categoria_id = escolher_categoria()
    if categoria_id is None:
        return

    nome = input("Novo nome da receita: ").strip()

    try:
        tempo_preparo = int(input("Novo tempo de preparo em minutos: "))
        porcoes = int(input("Nova quantidade de porcoes: "))
    except ValueError:
        print("Tempo de preparo e porcoes devem ser numeros inteiros.")
        return

    dificuldade = Prompt.ask(
        "Nova dificuldade",
        choices=DIFICULDADES,
        default="facil",
    )

    if not nome:
        print("O nome da receita e obrigatorio.")
        return

    try:
        with conectar() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    UPDATE receitas
                    SET nome = %s,
                        tempo_preparo = %s,
                        porcoes = %s,
                        dificuldade = %s,
                        categoria_id = %s
                    WHERE id = %s
                    """,
                    (
                        nome,
                        tempo_preparo,
                        porcoes,
                        dificuldade,
                        categoria_id,
                        receita_id,
                    ),
                )

                if cursor.rowcount == 0:
                    print("Receita nao encontrada.")
                    return

        print("Receita alterada com sucesso.")
    except Exception as erro:
        print(f"Erro ao alterar receita: {erro}")


def excluir_receita():
    receitas = listar_receitas()
    if not receitas:
        return

    try:
        receita_id = int(input("ID da receita que deseja excluir: "))
    except ValueError:
        print("ID invalido.")
        return

    confirmar = input("Tem certeza que deseja excluir? (s/n): ").strip().lower()
    if confirmar != "s":
        print("Exclusao cancelada.")
        return

    try:
        with conectar() as conn:
            with conn.cursor() as cursor:
                cursor.execute("DELETE FROM receitas WHERE id = %s", (receita_id,))

                if cursor.rowcount == 0:
                    print("Receita nao encontrada.")
                    return

        print("Receita excluida com sucesso.")
    except Exception as erro:
        print(f"Erro ao excluir receita: {erro}")


def pesquisar_receitas_avancado():
    print("\n===== PESQUISA AVANCADA =====")
    nome = input("Nome contem (pressione Enter para ignorar): ").strip()
    dificuldade = Prompt.ask(
        "Dificuldade",
        choices=["todas", *DIFICULDADES],
        default="todas",
    )

    tempo_maximo_texto = input(
        "Tempo maximo de preparo em minutos (pressione Enter para ignorar): "
    ).strip()

    filtros = []
    parametros = []

    if nome:
        filtros.append("r.nome ILIKE %s")
        parametros.append(f"%{nome}%")

    if dificuldade != "todas":
        filtros.append("r.dificuldade = %s")
        parametros.append(dificuldade)

    if tempo_maximo_texto:
        try:
            tempo_maximo = int(tempo_maximo_texto)
        except ValueError:
            print("Tempo maximo invalido.")
            return

        filtros.append("r.tempo_preparo <= %s")
        parametros.append(tempo_maximo)

    sql = """
        SELECT
            r.id,
            r.nome,
            r.tempo_preparo,
            r.porcoes,
            r.dificuldade,
            c.nome AS categoria
        FROM receitas r
        LEFT JOIN categorias c ON c.id = r.categoria_id
    """

    if filtros:
        sql += " WHERE " + " AND ".join(filtros)

    sql += " ORDER BY r.nome"

    try:
        with conectar() as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql, parametros)
                receitas = cursor.fetchall()

        if not receitas:
            print("Nenhuma receita encontrada para os filtros informados.")
            return

        print("\n===== RESULTADO DA PESQUISA =====")
        for receita in receitas:
            print(
                f"ID: {receita[0]} | Nome: {receita[1]} | "
                f"Tempo: {receita[2]} min | Porcoes: {receita[3]} | "
                f"Dificuldade: {receita[4]} | Categoria: {receita[5]}"
            )
    except Exception as erro:
        print(f"Erro ao pesquisar receitas: {erro}")


def gerar_grafico_receitas_por_categoria():
    try:
        with conectar() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT COALESCE(c.nome, 'Sem categoria') AS categoria,
                           COUNT(r.id) AS total
                    FROM receitas r
                    LEFT JOIN categorias c ON c.id = r.categoria_id
                    GROUP BY c.nome
                    ORDER BY total DESC, categoria
                    """
                )
                dados = cursor.fetchall()

        if not dados:
            print("Nao ha dados para gerar o grafico.")
            return

        categorias = [linha[0] for linha in dados]
        totais = [linha[1] for linha in dados]

        Path("graficos").mkdir(exist_ok=True)
        caminho = Path("graficos") / "receitas_por_categoria.png"

        plt.figure(figsize=(9, 5))
        plt.bar(categorias, totais)
        plt.title("Quantidade de receitas por categoria")
        plt.xlabel("Categoria")
        plt.ylabel("Quantidade")
        plt.xticks(rotation=30, ha="right")
        plt.tight_layout()
        plt.savefig(caminho)
        plt.close()

        print(f"Grafico gerado em: {caminho}")
    except Exception as erro:
        print(f"Erro ao gerar grafico: {erro}")


def gerar_pagina_web():
    try:
        with conectar() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT
                        r.id,
                        r.nome,
                        r.tempo_preparo,
                        r.porcoes,
                        r.dificuldade,
                        c.nome AS categoria
                    FROM receitas r
                    LEFT JOIN categorias c ON c.id = r.categoria_id
                    ORDER BY r.nome
                    """
                )
                receitas = cursor.fetchall()

        Path("web").mkdir(exist_ok=True)
        caminho = Path("web") / "receitas.html"

        linhas = []
        for receita in receitas:
            linhas.append(
                "<tr>"
                f"<td>{receita[0]}</td>"
                f"<td>{html.escape(str(receita[1]))}</td>"
                f"<td>{receita[2]}</td>"
                f"<td>{receita[3]}</td>"
                f"<td>{html.escape(str(receita[4]))}</td>"
                f"<td>{html.escape(str(receita[5] or 'Sem categoria'))}</td>"
                "</tr>"
            )

        conteudo = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <title>Receitas</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            margin: 40px;
            background: #f7f7f7;
        }}
        h1 {{
            color: #333;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            background: white;
        }}
        th, td {{
            border: 1px solid #ddd;
            padding: 10px;
            text-align: left;
        }}
        th {{
            background: #333;
            color: white;
        }}
    </style>
</head>
<body>
    <h1>Receitas cadastradas</h1>
    <table>
        <thead>
            <tr>
                <th>ID</th>
                <th>Nome</th>
                <th>Tempo de preparo</th>
                <th>Porcoes</th>
                <th>Dificuldade</th>
                <th>Categoria</th>
            </tr>
        </thead>
        <tbody>
            {''.join(linhas)}
        </tbody>
    </table>
</body>
</html>
"""

        caminho.write_text(conteudo, encoding="utf-8")
        print(f"Pagina web gerada em: {caminho}")
    except Exception as erro:
        print(f"Erro ao gerar pagina web: {erro}")


def gerar_backup_receitas():
    try:
        with conectar() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT
                        r.id,
                        r.nome,
                        r.tempo_preparo,
                        r.porcoes,
                        r.dificuldade,
                        c.nome AS categoria
                    FROM receitas r
                    LEFT JOIN categorias c ON c.id = r.categoria_id
                    ORDER BY r.id
                    """
                )
                receitas = cursor.fetchall()

        Path("backups").mkdir(exist_ok=True)
        data_hora = datetime.now().strftime("%Y%m%d_%H%M%S")
        caminho = Path("backups") / f"backup_receitas_{data_hora}.csv"

        with caminho.open("w", newline="", encoding="utf-8") as arquivo:
            escritor = csv.writer(arquivo)
            escritor.writerow(
                [
                    "id",
                    "nome",
                    "tempo_preparo",
                    "porcoes",
                    "dificuldade",
                    "categoria",
                ]
            )
            escritor.writerows(receitas)

        print(f"Backup gerado em: {caminho}")
    except Exception as erro:
        print(f"Erro ao gerar backup: {erro}")


def menu_receita():
    while True:
        print("\n===== RECEITAS =====")
        print("1 - Cadastrar")
        print("2 - Listar")
        print("3 - Alterar")
        print("4 - Excluir")
        print("0 - Voltar")

        op = input("Escolha: ")

        if op == "1":
            cadastrar_receita()
        elif op == "2":
            listar_receitas()
        elif op == "3":
            alterar_receita()
        elif op == "4":
            excluir_receita()
        elif op == "0":
            break
        else:
            print("Opcao invalida.")
