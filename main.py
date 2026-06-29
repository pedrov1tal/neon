from categoria import menu_categoria
from receita import (
    gerar_backup_receitas,
    gerar_grafico_receitas_por_categoria,
    gerar_pagina_web,
    menu_receita,
    pesquisar_receitas_avancado,
)


while True:
    print("\n==============================")
    print(" SISTEMA DE RECEITAS")
    print("==============================")
    print("1 - Categorias")
    print("2 - Receitas")
    print("3 - Pesquisa avancada")
    print("4 - Grafico")
    print("5 - Pagina Web")
    print("6 - Backup")
    print("0 - Sair")

    opcao = input("Escolha: ")

    if opcao == "1":
        menu_categoria()
    elif opcao == "2":
        menu_receita()
    elif opcao == "3":
        pesquisar_receitas_avancado()
    elif opcao == "4":
        gerar_grafico_receitas_por_categoria()
    elif opcao == "5":
        gerar_pagina_web()
    elif opcao == "6":
        gerar_backup_receitas()
    elif opcao == "0":
        print("Ate logo!")
        break
    else:
        print("Opcao invalida!")
