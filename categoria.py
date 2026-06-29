from conexao import conectar


def cadastrar_categoria():
    nome = input("Nome da categoria: ").strip()

    if not nome:
        print("O nome da categoria e obrigatorio.")
        return

    try:
        with conectar() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO categorias (nome) VALUES (%s)",
                    (nome,),
                )

        print("Categoria cadastrada com sucesso.")
    except Exception as erro:
        print(f"Erro ao cadastrar categoria: {erro}")


def listar_categorias():
    try:
        with conectar() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT id, nome FROM categorias ORDER BY id")
                categorias = cursor.fetchall()

        if not categorias:
            print("Nenhuma categoria cadastrada.")
            return []

        print("\n===== LISTA DE CATEGORIAS =====")
        for categoria in categorias:
            print(f"ID: {categoria[0]} | Nome: {categoria[1]}")

        return categorias
    except Exception as erro:
        print(f"Erro ao listar categorias: {erro}")
        return []


def alterar_categoria():
    categorias = listar_categorias()
    if not categorias:
        return

    try:
        categoria_id = int(input("ID da categoria que deseja alterar: "))
    except ValueError:
        print("ID invalido.")
        return

    novo_nome = input("Novo nome da categoria: ").strip()
    if not novo_nome:
        print("O novo nome e obrigatorio.")
        return

    try:
        with conectar() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    "UPDATE categorias SET nome = %s WHERE id = %s",
                    (novo_nome, categoria_id),
                )

                if cursor.rowcount == 0:
                    print("Categoria nao encontrada.")
                    return

        print("Categoria alterada com sucesso.")
    except Exception as erro:
        print(f"Erro ao alterar categoria: {erro}")


def excluir_categoria():
    categorias = listar_categorias()
    if not categorias:
        return

    try:
        categoria_id = int(input("ID da categoria que deseja excluir: "))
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
                cursor.execute(
                    "DELETE FROM categorias WHERE id = %s",
                    (categoria_id,),
                )

                if cursor.rowcount == 0:
                    print("Categoria nao encontrada.")
                    return

        print("Categoria excluida com sucesso.")
    except Exception as erro:
        print(
            "Erro ao excluir categoria. Verifique se existem receitas usando "
            f"essa categoria. Detalhes: {erro}"
        )


def menu_categoria():
    while True:
        print("\n===== CATEGORIAS =====")
        print("1 - Cadastrar")
        print("2 - Listar")
        print("3 - Alterar")
        print("4 - Excluir")
        print("0 - Voltar")

        op = input("Escolha: ")

        if op == "1":
            cadastrar_categoria()
        elif op == "2":
            listar_categorias()
        elif op == "3":
            alterar_categoria()
        elif op == "4":
            excluir_categoria()
        elif op == "0":
            break
        else:
            print("Opcao invalida.")
