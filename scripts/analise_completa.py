# análise_transacoes.py
"""
Análise de Transações Bancárias - Relatório Consolidado
Autor: [Seu Nome]
Data: [Data]
"""

import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
import datetime
import numpy as np

# Configuração de diretórios
caminho_dados = Path("data/transacoes.csv")
pasta_relatorios = Path("relatorios")
pasta_relatorios.mkdir(exist_ok=True)

# Configurar estilo visual profissional
plt.style.use('default')
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['axes.grid'] = True
plt.rcParams['grid.alpha'] = 0.3
plt.rcParams['axes.axisbelow'] = True

# Verificar se arquivo existe
if not caminho_dados.exists():
    print("❌ Arquivo de dados não encontrado.")
    print("📁 Verifique se o arquivo transacoes.csv está na pasta data/")
    exit()

# Carregar dados
print("📊 Carregando dados...")
dados = pd.read_csv(caminho_dados)

# Preparar dados
dados['data_transacao'] = pd.to_datetime(dados['data_transacao'], errors='coerce')
dados = dados[dados['data_transacao'].notna()]
dados['valor_absoluto'] = dados['valor_transacao'].abs()

print(f"✅ Dados preparados: {len(dados):,} registros válidos")

# Análise básica
periodo_inicio = dados['data_transacao'].min().strftime('%d/%m/%Y')
periodo_fim = dados['data_transacao'].max().strftime('%d/%m/%Y')
total_geral = dados['valor_absoluto'].sum()
media_geral = dados['valor_absoluto'].mean()

print(f"\n📈 PERÍODO ANALISADO: {periodo_inicio} a {periodo_fim}")
print(f"💰 VALOR TOTAL: R$ {total_geral:,.2f}")
print(f"📊 MÉDIA POR SAQUE: R$ {media_geral:,.2f}")

# Análise por conta
contas_ativas = dados['num_conta'].nunique()
print(f"👤 CONTAS ATIVAS: {contas_ativas}")

# Top 10 contas
movimentacao_contas = dados.groupby('num_conta').agg(
    total_sacado=('valor_absoluto', 'sum'),
    quantidade_saques=('valor_absoluto', 'count'),
    maior_saque=('valor_absoluto', 'max')
).round(2)

top_contas = movimentacao_contas.sort_values('total_sacado', ascending=False).head(10)

print("\n🏆 TOP 10 CONTAS POR MOVIMENTAÇÃO:")
for i, (conta, info) in enumerate(top_contas.iterrows(), 1):
    print(f"{i:2d}. Conta {conta}: R$ {info['total_sacado']:>10,.2f} "
          f"({info['quantidade_saques']:>3} saques)")

# Análise temporal
dados['ano_mes'] = dados['data_transacao'].dt.to_period('M')
dados['dia_semana'] = dados['data_transacao'].dt.day_name()
dados['hora'] = dados['data_transacao'].dt.hour
dados['mes'] = dados['data_transacao'].dt.month

# Evolução mensal
evolucao_mensal = dados.groupby('ano_mes').size()

# Dias da semana
dias_semana = ['Segunda', 'Terça', 'Quarta', 'Quinta', 'Sexta', 'Sábado', 'Domingo']
dados['dia_semana_pt'] = dados['dia_semana'].map({
    'Monday': 'Segunda', 'Tuesday': 'Terça', 'Wednesday': 'Quarta',
    'Thursday': 'Quinta', 'Friday': 'Sexta', 'Saturday': 'Sábado', 'Sunday': 'Domingo'
})
saques_por_dia = dados['dia_semana_pt'].value_counts().reindex(dias_semana)

print("\n📅 DISTRIBUIÇÃO POR DIA DA SEMANA:")
for dia, quantidade in saques_por_dia.items():
    print(f"   {dia}: {quantidade:>4} saques")

# Horário de pico
saques_por_hora = dados['hora'].value_counts().sort_index()
hora_pico = saques_por_hora.idxmax()
pico_quantidade = saques_por_hora.max()

print(f"\n🕐 HORÁRIO DE PICO: {hora_pico:02d}h ({pico_quantidade} saques)")

# Valores atípicos
q1 = dados['valor_absoluto'].quantile(0.25)
q3 = dados['valor_absoluto'].quantile(0.75)
iqr = q3 - q1
limite_superior = q3 + 1.5 * iqr

saques_elevados = dados[dados['valor_absoluto'] > limite_superior]
quantidade_elevados = len(saques_elevados)
valor_total_elevados = saques_elevados['valor_absoluto'].sum()

print(f"\n⚠️  SAQUES ELEVADOS (acima de R$ {limite_superior:,.2f}):")
print(f"   Quantidade: {quantidade_elevados:,}")
print(f"   Valor total: R$ {valor_total_elevados:,.2f}")

# Múltiplos saques mesmo dia
saques_por_dia_conta = dados.groupby(['num_conta', dados['data_transacao'].dt.date]).size()
contas_multiplos_saques = saques_por_dia_conta[saques_por_dia_conta > 3]

if not contas_multiplos_saques.empty:
    print(f"\n🔍 CONTAS COM MÚLTIPLOS SAQUES NO MESMO DIA:")
    for (conta, data), quantidade in contas_multiplos_saques.head(5).items():
        data_formatada = data.strftime('%d/%m/%Y') if hasattr(data, 'strftime') else data
        print(f"   Conta {conta}: {quantidade} saques em {data_formatada}")

# Gerar gráficos com visual melhorado
timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

# Criar figura com subplots
fig = plt.figure(figsize=(15, 12))
fig.suptitle('Análise de Transações Bancárias', fontsize=16, fontweight='bold', y=0.98)

# Gráfico 1: Distribuição de valores (95% superiores)
ax1 = plt.subplot(2, 2, 1)
dados_vis = dados[dados['valor_absoluto'] <= dados['valor_absoluto'].quantile(0.95)]
n, bins, patches = ax1.hist(dados_vis['valor_absoluto'], bins=30, color='#2E86AB', edgecolor='white', alpha=0.8, density=False)

# Melhorar visualização do histograma
ax1.set_title('Distribuição de Valores de Saque\n(95% superiores)', fontweight='bold', pad=15)
ax1.set_xlabel('Valor (R$)', fontweight='bold')
ax1.set_ylabel('Quantidade de Saques', fontweight='bold')
ax1.grid(True, alpha=0.2)

# Adicionar valor médio
ax1.axvline(media_geral, color='#E63946', linestyle='--', linewidth=2, 
           label=f'Média: R$ {media_geral:,.0f}')
ax1.legend()

# Gráfico 2: Evolução mensal
ax2 = plt.subplot(2, 2, 2)
meses = [str(period) for period in evolucao_mensal.index]
ax2.plot(meses, evolucao_mensal.values, marker='o', markersize=5, 
        linewidth=2.5, color='#F24236', markerfacecolor='white', markeredgewidth=2)

ax2.set_title('Evolução Mensal de Saques', fontweight='bold', pad=15)
ax2.set_xlabel('Mês', fontweight='bold')
ax2.set_ylabel('Quantidade de Saques', fontweight='bold')
ax2.tick_params(axis='x', rotation=45)
ax2.grid(True, alpha=0.2)

# Ajustar ticks para não ficar poluído
if len(meses) > 12:
    ax2.set_xticks(meses[::3])
else:
    ax2.set_xticks(meses)

# Gráfico 3: Distribuição por dia da semana
ax3 = plt.subplot(2, 2, 3)
cores_dias = ['#264653', '#2A9D8F', '#E9C46A', '#F4A261', '#E76F51', '#6A4C93', '#118AB2']
bars = ax3.bar(range(len(saques_por_dia)), saques_por_dia.values, 
              color=cores_dias, alpha=0.8, edgecolor='white', linewidth=1)

ax3.set_title('Distribuição por Dia da Semana', fontweight='bold', pad=15)
ax3.set_xlabel('Dia da Semana', fontweight='bold')
ax3.set_ylabel('Quantidade de Saques', fontweight='bold')
ax3.set_xticks(range(len(saques_por_dia)))
ax3.set_xticklabels([dia[:3] for dia in saques_por_dia.index], rotation=0)

# Adicionar valores nas barras
for bar in bars:
    height = bar.get_height()
    ax3.text(bar.get_x() + bar.get_width()/2., height + 5,
            f'{int(height):,}', ha='center', va='bottom', fontsize=9)

# Gráfico 4: Distribuição por horário
ax4 = plt.subplot(2, 2, 4)
horas = [f'{h:02d}h' for h in saques_por_hora.index]
ax4.bar(horas, saques_por_hora.values, color='#6A4C93', alpha=0.8, 
       edgecolor='white', linewidth=1)

ax4.set_title('Distribuição por Horário do Dia', fontweight='bold', pad=15)
ax4.set_xlabel('Horário', fontweight='bold')
ax4.set_ylabel('Quantidade de Saques', fontweight='bold')
ax4.tick_params(axis='x', rotation=45)

# Destacar horário de pico
pico_index = horas.index(f'{hora_pico:02d}h')
ax4.patches[pico_index].set_facecolor('#E63946')

# Ajustar layout
plt.tight_layout()
plt.subplots_adjust(top=0.93, hspace=0.3, wspace=0.25)

# Salvar gráficos
arquivo_graficos = pasta_relatorios / f"graficos_analise_{timestamp}.png"
plt.savefig(arquivo_graficos, dpi=300, bbox_inches='tight', facecolor='white')
plt.close()

# Gráfico adicional: Top 10 contas
plt.figure(figsize=(12, 8))
cores_contas = plt.cm.viridis(np.linspace(0, 1, len(top_contas)))
bars = plt.bar(range(len(top_contas)), top_contas['total_sacado'], 
              color=cores_contas, alpha=0.8, edgecolor='white', linewidth=1)

plt.title('Top 10 Contas por Volume Financeiro', fontweight='bold', pad=20, fontsize=14)
plt.xlabel('Contas', fontweight='bold', fontsize=12)
plt.ylabel('Valor Total Sacado (R$)', fontweight='bold', fontsize=12)
plt.xticks(range(len(top_contas)), [f'Conta {conta}' for conta in top_contas.index], rotation=45)

# Formatar eixo Y em reais
plt.gca().yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'R$ {x:,.0f}'))

# Adicionar valores nas barras
for i, (bar, (conta, info)) in enumerate(zip(bars, top_contas.iterrows())):
    height = bar.get_height()
    plt.text(bar.get_x() + bar.get_width()/2., height + 1000,
            f'R$ {info["total_sacado"]:,.0f}\n({info["quantidade_saques"]} saques)',
            ha='center', va='bottom', fontsize=9, fontweight='bold')

plt.grid(True, alpha=0.2)
plt.tight_layout()

arquivo_top_contas = pasta_relatorios / f"top_contas_{timestamp}.png"
plt.savefig(arquivo_top_contas, dpi=300, bbox_inches='tight', facecolor='white')
plt.close()

# Exportar dados
arquivo_csv = pasta_relatorios / f"dados_processados_{timestamp}.csv"
dados.to_csv(arquivo_csv, index=False, encoding='utf-8-sig')

# Relatório resumido
arquivo_relatorio = pasta_relatorios / f"relatorio_{timestamp}.txt"

with open(arquivo_relatorio, 'w', encoding='utf-8') as f:
    f.write("RELATÓRIO DE ANÁLISE DE TRANSAÇÕES\n")
    f.write("=" * 50 + "\n\n")
    
    f.write(f"Período analisado: {periodo_inicio} a {periodo_fim}\n")
    f.write(f"Total de registros: {len(dados):,}\n")
    f.write(f"Valor total movimentado: R$ {total_geral:,.2f}\n")
    f.write(f"Média por saque: R$ {media_geral:,.2f}\n")
    f.write(f"Contas ativas: {contas_ativas}\n\n")
    
    f.write("TOP 10 CONTAS:\n")
    for i, (conta, info) in enumerate(top_contas.iterrows(), 1):
        f.write(f"{i:2d}. Conta {conta}: R$ {info['total_sacado']:>10,.2f} "
               f"({info['quantidade_saques']:>3} saques)\n")
    
    f.write(f"\nSaques elevados: {quantidade_elevados:,} "
           f"(acima de R$ {limite_superior:,.2f})\n")
    
    f.write("\nDISTRIBUIÇÃO TEMPORAL:\n")
    f.write(f"Horário de pico: {hora_pico:02d}h\n")
    for dia, quantidade in saques_por_dia.items():
        f.write(f"{dia}: {quantidade:>4} saques\n")

print(f"\n✅ Análise concluída!")
print(f"📊 Gráficos principais: {arquivo_graficos}")
print(f"📈 Top contas: {arquivo_top_contas}")
print(f"💾 Dados: {arquivo_csv}")
print(f"📋 Relatório: {arquivo_relatorio}")
print(f"\n📁 Arquivos salvos em: {pasta_relatorios}/")