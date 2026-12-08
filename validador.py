"""Leitura e validacao de dados logisticos, sem alterar o CSV original."""
import csv
import math
from pathlib import Path

CAMPOS = ('Peso (kg)', 'Altura (cm)', 'Largura (cm)', 'Comprimento (cm)')
LIMITES = (30, 100, 100, 100)


def numero(valor):
    return float(str(valor).strip().replace(',', '.'))


def analisar(caminho, limites=LIMITES):
    if len(limites) != 4 or any(not math.isfinite(x) or x <= 0 for x in limites):
        raise ValueError('Informe quatro limites positivos e finitos.')
    dados = Path(caminho).read_bytes()
    try:
        texto = dados.decode('utf-8-sig')
    except UnicodeDecodeError:
        texto = dados.decode('cp1252')
    import io
    primeira = texto.splitlines()[0] if texto.splitlines() else ''
    separador = ';' if primeira.count(';') >= primeira.count(',') else ','
    leitor = csv.DictReader(io.StringIO(texto), delimiter=separador)
    if not set(('Nome', 'SKU', *CAMPOS)).issubset(leitor.fieldnames or []):
        raise ValueError('CSV sem as colunas obrigatorias da Nuvemshop.')
    resultados = []
    nomes = {}
    for linha in leitor:
        if not any(v for v in linha.values()):
            continue
        chave = (linha.get('Identificador URL') or '').strip()
        nome = (linha.get('Nome') or '').strip()
        if chave and nome:
            nomes[chave] = nome
        nome = nome or nomes.get(chave) or '(Nome nao informado)'
        problemas = []
        valores = []
        for campo, limite in zip(CAMPOS, limites):
            bruto = (linha.get(campo) or '').strip()
            valores.append(bruto)
            if not bruto:
                problemas.append(f'{campo}: ausente')
                continue
            try:
                n = numero(bruto)
                if not math.isfinite(n):
                    raise ValueError()
            except ValueError:
                problemas.append(f'{campo}: nao numerico ou nao finito')
                continue
            if n <= 0:
                problemas.append(f'{campo}: deve ser positivo')
            elif n > limite:
                problemas.append(f'{campo}: acima do limite ({limite:g})')
        resultados.append((nome, linha.get('SKU') or '', *valores, '; '.join(problemas)))
    return resultados


def exportar(caminho, resultados):
    with open(caminho, 'w', encoding='utf-8-sig', newline='') as arquivo:
        escritor = csv.writer(arquivo, delimiter=';')
        escritor.writerow(('Nome', 'SKU', *CAMPOS, 'Inconsistencias'))
        escritor.writerows(r for r in resultados if r[-1])
