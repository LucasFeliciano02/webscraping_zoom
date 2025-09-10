# Web Scrap

Este projeto é uma aplicação em Python que automatiza a pesquisa de produtos no site **[Zoom.com.br](http://www.zoom.com.br)**. Ele coleta informações relevantes, organiza os resultados e gera rankings para apoiar na tomada de decisão de compra.

## 📌 Funcionalidades

- Realiza buscas no site **Zoom.com.br**
- Coleta dados de produtos utilizando três critérios de ordenação:
  - Mais relevante
  - Menor preço
  - Melhor avaliado
- Analisa até **3 páginas de resultados** para cada critério
- Identifica os produtos que aparecem com maior frequência
- Gera um **ranking dos produtos mais recorrentes**
- Extrai informações detalhadas sobre os **5 melhores produtos**
- Exporta os resultados em formatos **CSV e JSON**

## ⚙️ Requisitos

- Python **3.6+**
- Selenium **4.15.2**
- Chrome/Chromium (navegador instalado)

## 🚀 Instalação

1. Crie e ative um ambiente virtual:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate   # Linux/Mac
   .venv\Scripts\activate      # Windows
   ```
