import streamlit as st
from docxtpl import DocxTemplate
from datetime import datetime
import io
import string

# Configuração da página
st.set_page_config(page_title="Gerador de Atas 3IPI - Natal", layout="centered", page_icon="📝")

# --- LOGOTIPO E TÍTULO ---
col_logo, col_titulo = st.columns([1, 4])
with col_logo:
    # Ajuste o nome do arquivo se necessário
    st.image("LOGO 3IPI.png", width=100)

st.title("📝 Gerador de Atas Automático")
st.markdown("### 3ª Igreja Presbiteriana Independente do Natal")
st.divider()

# --- SEÇÃO 1: DADOS BÁSICOS ---
with st.expander("📅 Dados Gerais da Reunião", expanded=True):
    col1, col2 = st.columns(2)
    with col1:
        numero_ata = st.text_input("Número da Ata", value="389")
        data_input = st.date_input("Data da Reunião", datetime.now())
        data = data_input.strftime("%d/%m/%Y")
        ano = data_input.year
    with col2:
        hora = st.text_input("Hora de Início", value="20h00")
        local = st.text_input("Local", value="Templo da 3ª IPI Natal")
    
    endereco = st.text_input("Endereço Completo", value="Rua São Geraldo, 142, Quintas, Natal-RN, CEP 59035-260")

# --- SEÇÃO 2: PESSOAS ---
with st.expander("👥 Participantes e Convidados"):
    presentes = st.text_area("Presentes")
    ausentes = st.text_input("Ausentes", value="Nenhum")
    convidados = st.text_input("Convidados")
    seu_nome_secretario = st.text_input("Nome do Secretário", value="Eduardo Coelho Cosme")
    
# --- SEÇÃO 3: ABERTURA E FECHAMENTO ---
with st.expander("⛪ Liturgia e Encerramento"):
    col3, col4 = st.columns(2)
    with col3:
        quem_orou = st.text_input("Quem fez a oração inicial?")
        leitura_biblica = st.text_input("Leitura Bíblica", value="Provérbios 16.9")
    with col4:
        hora_fim = st.text_input("Hora de Término", value="22h00")
        quem_encerrou = st.text_input("Quem fez a oração final?")

# --- SEÇÃO 4: RESOLUÇÕES ---
st.subheader("📌 Resoluções")
st.info("As resoluções aparecerão em sequência: A), B), C)...")

if 'lista_resolucoes' not in st.session_state:
    st.session_state.lista_resolucoes = [{"resolucao": ""}]

def adicionar_resolucao():
    st.session_state.lista_resolucoes.append({"resolucao": ""})

def remover_resolucao():
    if len(st.session_state.lista_resolucoes) > 1:
        st.session_state.lista_resolucoes.pop()

# Interface de preenchimento
for i, item in enumerate(st.session_state.lista_resolucoes):
    # Gera a letra maiúscula para mostrar na tela (A, B, C...)
    letra_tela = string.ascii_uppercase[i] if i < 26 else i
    st.session_state.lista_resolucoes[i]["resolucao"] = st.text_area(f"Resolução {letra_tela})", key=f"res_{i}")

col_btn1, col_btn2 = st.columns(2)
with col_btn1:
    st.button("➕ Adicionar Próxima", on_click=adicionar_resolucao)
with col_btn2:
    st.button("❌ Remover Última", on_click=remover_resolucao)

# --- BOTÃO FINAL: GERAR ATA ---
st.divider()
if st.button("🚀 GERAR DOCUMENTO AGORA", use_container_width=True):
    try:
        doc = DocxTemplate("Ata Padrao.docx")
        
        # Criando a lista com letras MAIÚSCULAS para o Word
        resolucoes_formatadas = []
        alfabeto_maiusculo = list(string.ascii_uppercase)
        
        for idx, item in enumerate(st.session_state.lista_resolucoes):
            # Se passar de 26 (Z), ele usa o número, mas dificilmente uma ata terá tantas resoluções
            letra = alfabeto_maiusculo[idx] if idx < 26 else str(idx + 1)
            resolucoes_formatadas.append({
                "letra": letra,
                "texto": item["resolucao"].strip()
            })
        
        dados = {
            "numero_ata": numero_ata,
            "ano": ano,
            "data": data,
            "hora": hora,
            "local": local,
            "endereco": endereco,
            "presentes": presentes,
            "ausentes": ausentes,
            "convidados": convidados,
            "quem_orou": quem_orou,
            "leitura_biblica": leitura_biblica,
            "itens_reuniao": resolucoes_formatadas,
            "hora_fim": hora_fim,
            "quem_encerrou": quem_encerrou,
            "seu_nome_secretario": seu_nome_secretario
        }
        
        doc.render(dados)
        buffer = io.BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        
        st.success("✅ Ata gerada com sucesso!")
        st.download_button(
            label="⬇️ Baixar Ata em Word",
            data=buffer,
            file_name=f"Ata_{numero_ata}.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )
    except Exception as e:
        st.error(f"Erro: {e}")