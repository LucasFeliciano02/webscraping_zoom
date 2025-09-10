from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
from collections import Counter
from selenium.webdriver.support.ui import Select
import csv
import os
import json

# Configuração do navegador
opcoes = Options()
opcoes.add_argument("--start-maximized")

preferencias = {
    "profile.default_content_setting_values.notifications": 2
}
opcoes.add_experimental_option("prefs", preferencias)

navegador = webdriver.Chrome(options=opcoes)
navegador.get("https://www.zoom.com.br")

# Função para aceitar cookies / fechar popups
def dispensar_popups():
    # cookies
    try:
        botao_concordar = WebDriverWait(navegador, 3).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "button.PrivacyPolicy_Button__1RxwB"))
        )
        botao_concordar.click()
        print("Botão 'Concordar' clicado!")
    except Exception as erro:
        print("Erro ao fechar popup de cookies.")
        print(erro)

    # pesquisa de opinião
    try:
        botao_pesquisa = WebDriverWait(navegador, 3).until(
            EC.element_to_be_clickable((By.XPATH, "//button[.//svg[contains(@class,'fb-h-6')]]"))
        )
        botao_pesquisa.click()
        print("Popup de pesquisa fechado!")
    except Exception as erro:
        print("Erro ao fechar popup de pesquisa.")
        print(erro)
        
    # botão de propaganda (botão X)
    try:
        botao_propaganda = WebDriverWait(navegador, 3).until(
            EC.element_to_be_clickable((By.XPATH, "//button[./svg/path[@id='icon' and @d='M13.295.705a.997.997 0 0 0-1.41 0L7 5.59 2.115.705a.997.997 0 1 0-1.41 1.41L5.59 7 .705 11.885a.997.997 0 0 0 1.41 1.41L7 8.41l4.885 4.885a.997.997 0 1 0 1.41-1.41L8.41 7l4.885-4.885a.997.997 0 0 0 0-1.41Z']]"))
        )
        botao_propaganda.click()
        print("Popup de propaganda fechado!")
    except Exception as erro:
        print("Erro ao fechar popup de propaganda.")
        print(erro)


# Função para coletar os produtos de uma página
def extrair_itens():
    itens = []
    cartoes = navegador.find_elements(By.CSS_SELECTOR, "div[data-testid='product-card']")

    for cartao in cartoes:
        try:
            titulo = cartao.find_element(By.CSS_SELECTOR, "h2[data-testid='product-card::name']").text
            preco = cartao.find_element(By.CSS_SELECTOR, "p[data-testid='product-card::price']").text
            url = cartao.find_element(By.TAG_NAME, "a").get_attribute("href")
            itens.append((titulo, preco, url))
        except Exception as erro:
            print("Erro ao coletar informações do produto.")
            print(erro)
            continue
    return itens

# Função para navegar pelas páginas
def percorrer_paginas(qtd_paginas=3):
    itens_coletados = []
    for indice in range(qtd_paginas):
        time.sleep(3)
        navegador.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(3)
        itens_pagina = extrair_itens()
        itens_coletados.extend(itens_pagina)

        # Ir para próxima (até qtd_paginas)
        try:
            proxima_pagina = navegador.find_element(By.XPATH, f"//a[@aria-label='Página {indice+2}']")
            navegador.execute_script("arguments[0].click();", proxima_pagina)
        except Exception as erro:
            print("Erro ao navegar para a próxima página.")
            print(erro)
            break
    return itens_coletados

# Função de busca
def rodar_busca(ordenacao="Mais relevante"):
    navegador.get("https://www.zoom.com.br/")
    dispensar_popups()

    # Caixa de busca
    campo_busca = WebDriverWait(navegador, 10).until(
        EC.presence_of_element_located((By.CLASS_NAME, "SearchInput_Input__W2vzU"))
    )
    campo_busca.clear()
    campo_busca.send_keys("iphone")
    campo_busca.send_keys(Keys.ENTER)

    # Aguarda resultados
    WebDriverWait(navegador, 10).until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR, "div[data-testid='product-card']"))
    )

    dispensar_popups()

    seletor_ordenacao = navegador.find_element(By.ID, "orderBy")
    dropdown_ordenacao = Select(seletor_ordenacao)
    dropdown_ordenacao.select_by_visible_text(ordenacao)

    time.sleep(5)

    # Coleta os produtos das 3 páginas
    return percorrer_paginas(3)

# Rodando os 3 testes
itens_relevancia = rodar_busca("Mais relevante")
itens_menor_preco = rodar_busca("Menor preço")
itens_melhor_avaliado = rodar_busca("Melhor avaliado")

# Contabilizar quais aparecem mais vezes
todos_itens = itens_relevancia + itens_menor_preco + itens_melhor_avaliado
titulos = [i[0] for i in todos_itens]
frequencias = Counter(titulos)

# Exibir os que mais aparecem
print("Produtos mais frequentes nos 3 filtros:")
itens_mais_recorrentes = []

for titulo, qtd in frequencias.most_common(5):
    print(f"{titulo} - apareceu {qtd} vezes")
    itens_mais_recorrentes.append({"nome": titulo, "frequencia": qtd})

if not os.path.exists('../resultados'):
    os.makedirs('../resultados')

# Salvar os resultados em um arquivo CSV (top 5)
caminho_csv_top5 = '../resultados/produtos_mais_frequentes.csv'
with open(caminho_csv_top5, 'w', newline='', encoding='utf-8') as arquivo_csv:
    colunas = ['nome', 'frequencia']
    escritor = csv.DictWriter(arquivo_csv, fieldnames=colunas)
    
    escritor.writeheader()
    for item in itens_mais_recorrentes:
        escritor.writerow(item)

# Ranking completo em CSV
caminho_csv_completo = '../resultados/ranking_completo.csv'
with open(caminho_csv_completo, 'w', newline='', encoding='utf-8') as arquivo_csv:
    colunas = ['nome', 'frequencia']
    escritor = csv.DictWriter(arquivo_csv, fieldnames=colunas)
    
    escritor.writeheader()
    for titulo, qtd in frequencias.most_common():
        escritor.writerow({"nome": titulo, "frequencia": qtd})

# Detalhes completos dos 5 produtos mais frequentes
detalhes_top5 = []
nomes_top5 = [p["nome"] for p in itens_mais_recorrentes]

for item in todos_itens:
    titulo, preco, url = item
    if titulo in nomes_top5 and not any(d["nome"] == titulo for d in detalhes_top5):
        detalhes_top5.append({
            "nome": titulo,
            "preco": preco,
            "link": url,
            "frequencia": frequencias[titulo]
        })

# Detalhes em CSV
caminho_csv_detalhes = '../resultados/top5_produtos_detalhes.csv'
with open(caminho_csv_detalhes, 'w', newline='', encoding='utf-8') as arquivo_csv:
    colunas = ['nome', 'preco', 'link', 'frequencia']
    escritor = csv.DictWriter(arquivo_csv, fieldnames=colunas)
    
    escritor.writeheader()
    for registro in detalhes_top5:
        escritor.writerow(registro)

# Resultados em formato JSON
caminho_json_completo = '../resultados/ranking_completo.json'
with open(caminho_json_completo, 'w', encoding='utf-8') as arquivo_json:
    # Ranking completo
    ranking_total = [{"nome": titulo, "frequencia": qtd} for titulo, qtd in frequencias.most_common()]
    json.dump(ranking_total, arquivo_json, ensure_ascii=False, indent=4)

# Detalhes dos top 5 em JSON
caminho_json_detalhes = '../resultados/top5_produtos_detalhes.json'
with open(caminho_json_detalhes, 'w', encoding='utf-8') as arquivo_json:
    json.dump(detalhes_top5, arquivo_json, ensure_ascii=False, indent=4)

print("\nArquivos salvos na pasta 'resultados':")
print(f"Top 5 produtos: {os.path.basename(caminho_csv_top5)}")
print(f"Ranking completo: {os.path.basename(caminho_csv_completo)}")
print(f"Detalhes dos top 5 produtos: {os.path.basename(caminho_csv_detalhes)}")
print(f"Ranking completo (JSON): {os.path.basename(caminho_json_completo)}")
print(f"Detalhes dos top 5 (JSON): {os.path.basename(caminho_json_detalhes)}")

navegador.quit()
