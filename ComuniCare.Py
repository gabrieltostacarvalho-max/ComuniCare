import customtkinter as ctk
from PIL import Image, ImageEnhance
import os
import sqlite3
import threading

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

janela = ctk.CTk()
janela.title("ComuniCare - Sistema De Triagem")
janela.after(0, lambda: janela.state('zoomed'))

proxima_senha_normal = 1
proxima_senha_agendado = 1

COR_PAINEL_LATERAL = ("#EBF2F7", "#1A202C")
COR_BARRA_TOPO = ("#0F2D59", "#111827")
COR_TEXTO_PRINCIPAL = ("#0F2D59", "#F7FAFC")
COR_TEXTO_SECUNDARIO = ("#4A5568", "#CBD5E0")
COR_BOTAO_PADRAO_BG = ("#FFFFFF", "#2D3748")
COR_BOTAO_PADRAO_TXT = ("#0F2D59", "#FFFFFF")
COR_BOTAO_PADRAO_HOVER = ("#DCE6F1", "#4A5568")
COR_CONTAINER_ACESSIBILIDADE = ("#DCE6F1", "#2D3748")

def conectar_banco():
    conexao = sqlite3.connect("comunicare_triagem.db")
    cursor = conexao.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pacientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            cpf TEXT UNIQUE NOT NULL,
            data_nascimento TEXT NOT NULL,
            sintomas TEXT,
            alergias TEXT,
            status_triagem TEXT DEFAULT 'Aguardando'
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS agendamentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cpf_paciente TEXT NOT NULL,
            especialidade TEXT NOT NULL,
            medico TEXT NOT NULL,
            horario TEXT NOT NULL
        )
    """)
    
    cursor.execute("SELECT COUNT(*) FROM agendamentos")
    if cursor.fetchone()[0] == 0:
        cursor.execute("""
            INSERT INTO agendamentos (cpf_paciente, especialidade, medico, horario)
            VALUES ('111.111.111-11', 'Cardiologia', 'Dr. Carlos Roberto', '14:30')
        """)
        
    conexao.commit()
    conexao.close()

conectar_banco()

# Configuração da imagem de fundo do totem
caminho_imagem = r"C:\Users\gabri\OneDrive\Documentos\Project_ComuniCare\Teste\fundo.png"

try:
    img_original = Image.open(caminho_imagem)
    filtro_brilho = ImageEnhance.Brightness(img_original)
    img_tratada = filtro_brilho.enhance(0.65) 
    
    imagem_fundo = ctk.CTkImage(
        light_image=img_tratada,
        dark_image=img_tratada,
        size=(1920, 1080)
    )
    label_fundo = ctk.CTkLabel(master=janela, image=imagem_fundo, text="")
except Exception:
    label_fundo = ctk.CTkLabel(master=janela, fg_color=("#DCE6F1", "#1A202C"), text="")

label_fundo.place(x=0, y=0, relwidth=1, relheight=1)

frame_lateral = ctk.CTkFrame(master=janela, width=540, fg_color=COR_PAINEL_LATERAL, corner_radius=0)
frame_lateral.pack(side="left", fill="y")
frame_lateral.pack_propagate(False)

entradas_cadastro = {}
cpf_global = ""  
nome_global = "" 

# Funções do teclado numérico na tela
def digita_num(num):
    texto_atual = entrada_cpf.get()
    if len(texto_atual) < 14:
        entrada_cpf.insert(ctk.END, num)
        formata_cpf()

def apaga_num():
    texto_atual = entrada_cpf.get()
    if texto_atual:
        entrada_cpf.delete(len(texto_atual)-1, ctk.END)
        formata_cpf()

# Máscaras de input (CPF e Data)
def formata_cpf(event=None):
    texto = entrada_cpf.get().replace(".", "").replace("-", "")
    texto_limpo = "".join([c for c in texto if c.isdigit()])
    
    fmt = ""
    if len(texto_limpo) <= 3:
        fmt = texto_limpo
    elif len(texto_limpo) <= 6:
        fmt = f"{texto_limpo[:3]}.{texto_limpo[3:]}"
    elif len(texto_limpo) <= 9:
        fmt = f"{texto_limpo[:3]}.{texto_limpo[3:6]}.{texto_limpo[6:]}"
    else:
        fmt = f"{texto_limpo[:3]}.{texto_limpo[3:6]}.{texto_limpo[6:9]}-{texto_limpo[9:11]}"
        
    entrada_cpf.delete(0, ctk.END)
    entrada_cpf.insert(0, fmt)

def formata_data(event=None):
    texto = entrada_data.get().replace("/", "")
    texto_limpo = "".join([c for c in texto if c.isdigit()])
    
    fmt = ""
    if len(texto_limpo) <= 2:
        fmt = texto_limpo
    elif len(texto_limpo) <= 4:
        fmt = f"{texto_limpo[:2]}/{texto_limpo[2:]}"
    else:
        fmt = f"{texto_limpo[:2]}/{texto_limpo[2:4]}/{texto_limpo[4:8]}"
        
    entrada_data.delete(0, ctk.END)
    entrada_data.insert(0, fmt)

def formata_cpf_generico(campo_entry):
    texto = campo_entry.get().replace(".", "").replace("-", "")
    texto_limpo = "".join([c for c in texto if c.isdigit()])
    fmt = ""
    if len(texto_limpo) <= 3:
        fmt = texto_limpo
    elif len(texto_limpo) <= 6:
        fmt = f"{texto_limpo[:3]}.{texto_limpo[3:]}"
    elif len(texto_limpo) <= 9:
        fmt = f"{texto_limpo[:3]}.{texto_limpo[3:6]}.{texto_limpo[6:]}"
    else:
        fmt = f"{texto_limpo[:3]}.{texto_limpo[3:6]}.{texto_limpo[6:9]}-{texto_limpo[9:11]}"
    campo_entry.delete(0, ctk.END)
    campo_entry.insert(0, fmt)

def verificar_cpf():
    global cpf_global, nome_global
    cpf_global = entrada_cpf.get()
    
    conexao = sqlite3.connect("comunicare_triagem.db")
    cursor = conexao.cursor()
    cursor.execute("SELECT nome FROM pacientes WHERE cpf = ?", (cpf_global,))
    resultado = cursor.fetchone()
    conexao.close()
    
    if resultado:
        nome_global = resultado[0]
        ir_para_sintomas_existente()
    else:
        mostrar_popup_erro()

def finalizar_cadastro():
    global cpf_global, nome_global
    nome_global = entradas_cadastro["Nome Completo:"].get()
    cpf_global = entradas_cadastro["CPF:"].get()
    data_nasc = entradas_cadastro["Data de Nascimento:"].get()
    sintomas = entradas_cadastro["O que está sentindo? (Sintomas):"].get()
    alergias = entradas_cadastro["Possui alguma alergia?:"].get()
    
    if nome_global == "" or cpf_global == "" or data_nasc == "":
        return

    try:
        conexao = sqlite3.connect("comunicare_triagem.db")
        cursor = conexao.cursor()
        cursor.execute("""
            INSERT INTO pacientes (nome, cpf, data_nascimento, sintomas, alergias) 
            VALUES (?, ?, ?, ?, ?)
        """, (nome_global, cpf_global, data_nasc, sintomas, alergias))
        conexao.commit()
        conexao.close()
        
        processar_triagem(sintomas)
        
    except sqlite3.IntegrityError:
        print("Erro: Este CPF já está cadastrado.")

# Tela de captação de sintomas para quem já tem cadastro
def ir_para_sintomas_existente():
    for widget in frame_lateral.winfo_children():
        widget.destroy()

    frame_marca_sint = ctk.CTkFrame(master=frame_lateral, fg_color=COR_BARRA_TOPO, height=100, corner_radius=0)
    frame_marca_sint.place(x=0, y=0, relwidth=1)
    
    lbl_logo_sint = ctk.CTkLabel(master=frame_marca_sint, text="🏥  Triagem Atual", font=("Helvetica", 24, "bold"), text_color="#FFFFFF")
    lbl_logo_sint.pack(expand=True)

    lbl_boas_vindas = ctk.CTkLabel(master=frame_lateral, text=f"Olá, {nome_global.split()[0]}!", font=("Helvetica", 24, "bold"), text_color=COR_TEXTO_PRINCIPAL)
    lbl_boas_vindas.place(relx=0.5, rely=0.20, anchor="center")

    lbl_pergunta = ctk.CTkLabel(master=frame_lateral, text="O que você está sentindo hoje?\n(Informe seus sintomas atuais)", font=("Helvetica", 16), text_color=COR_TEXTO_SECUNDARIO, justify="center")
    lbl_pergunta.place(relx=0.5, rely=0.28, anchor="center")

    global entrada_sintoma_atual
    entrada_sintoma_atual = ctk.CTkEntry(
        master=frame_lateral, placeholder_text="Ex: Dor de cabeça, febre, enjoo...", width=440, height=60, 
        font=("Helvetica", 16), fg_color=("#FFFFFF", "#2D3748"), text_color=COR_TEXTO_PRINCIPAL, corner_radius=12
    )
    entrada_sintoma_atual.place(relx=0.5, rely=0.40, anchor="center")

    def atualizar_e_triar():
        sintomas_digitados = entrada_sintoma_atual.get()
        if sintomas_digitados.strip() == "":
            return
            
        conexao = sqlite3.connect("comunicare_triagem.db")
        cursor = conexao.cursor()
        cursor.execute("UPDATE pacientes SET sintomas = ? WHERE cpf = ?", (sintomas_digitados, cpf_global))
        conexao.commit()
        conexao.close()

        processar_triagem(sintomas_digitados)

    btn_confirmar_sint = ctk.CTkButton(
        master=frame_lateral, text="Continuar Triagem  ▶", font=("Helvetica", 18, "bold"),
        fg_color=("#10B981", "#059669"), hover_color=("#059669", "#047857"), text_color="white", width=440, height=65, corner_radius=16,
        command=atualizar_e_triar
    )
    btn_confirmar_sint.place(relx=0.5, rely=0.75, anchor="center")

    btn_cancelar = ctk.CTkButton(
        master=frame_lateral, text="Cancelar e Voltar", font=("Helvetica", 14, "bold"),
        fg_color="transparent", hover_color=COR_BOTAO_PADRAO_HOVER, text_color=COR_TEXTO_SECUNDARIO, width=440, height=40,
        corner_radius=12, command=voltar_inicio
    )
    btn_cancelar.place(relx=0.5, rely=0.85, anchor="center")

# Lógica de análise de risco 
def processar_triagem(texto_sintomas):
    gatilhos_graves = [
        "dor no peito", "infarto", "falta de ar", "nao consigo respirar", 
        "problemas respiratorios", "dificuldade para respirar",
        "perda de visao", "visao embaçada", "desmaio", "convulsao", "avc", 
        "derrame", "paralisia", "hemorragia", "sangramento forte"
    ]
    
    sintomas_limpos = texto_sintomas.lower().strip()
    eh_urgente = False
    for gatilho in gatilhos_graves:
        if gatilho in sintomas_limpos:
            eh_urgente = True
            break
            
    if eh_urgente:
        mostrar_tela_emergencia(nome_global)
    else:
        verificar_fluxo_agendamento(nome_global)

def verificar_fluxo_agendamento(nome_paciente):
    conexao = sqlite3.connect("comunicare_triagem.db")
    cursor = conexao.cursor()
    cursor.execute("SELECT especialidade, medico, horario FROM agendamentos WHERE cpf_paciente = ?", (cpf_global,))
    agendamento = cursor.fetchone()
    conexao.close()

    if agendamento:
        especialidade, medico, horario = agendamento
        mostrar_tela_agendado_encontrado(nome_paciente, especialidade, medico, horario)
    else:
        mostrar_tela_opcoes_consulta(nome_paciente)

def mostrar_popup_erro():
    global frame_popup
    frame_popup = ctk.CTkFrame(master=frame_lateral, fg_color=COR_PAINEL_LATERAL, border_width=2, border_color=COR_TEXTO_PRINCIPAL, corner_radius=20)
    frame_popup.place(relx=0.05, rely=0.15, relwidth=0.9, relheight=0.75)
    
    lbl_alerta = ctk.CTkLabel(master=frame_popup, text="⚠️", font=("Helvetica", 60))
    lbl_alerta.pack(pady=(40, 10))
    
    lbl_msg = ctk.CTkLabel(master=frame_popup, text="CPF não encontrado!", font=("Helvetica", 24, "bold"), text_color=("#E53E3E", "#FC8181"))
    lbl_msg.pack(pady=(0, 15))
    
    lbl_pergunta = ctk.CTkLabel(
        master=frame_popup, text="Você digitou o número incorreto ou\ndeseja realizar um novo cadastro?", 
        font=("Helvetica", 16), text_color=COR_TEXTO_PRINCIPAL, justify="center"
    )
    lbl_pergunta.pack(pady=(0, 45))
    
    btn_corrigir = ctk.CTkButton(
        master=frame_popup, text="✏️  Corrigir CPF", font=("Helvetica", 18, "bold"),
        fg_color=("#718096", "#4A5568"), hover_color=("#4A5568", "#2D3748"), text_color="white", width=380, height=65, corner_radius=14,
        command=fechar_popup
    )
    btn_corrigir.pack(pady=(0, 15))
    
    btn_cadastrar = ctk.CTkButton(
        master=frame_popup, text="📝  Fazer Novo Cadastro", font=("Helvetica", 18, "bold"),
        fg_color=("#10B981", "#059669"), hover_color=("#059669", "#047857"), text_color="white", width=380, height=65, corner_radius=14,
        command=ir_para_cadastro
    )
    btn_cadastrar.pack()

def fechar_popup():
    frame_popup.place_forget()

# Renderização da tela inicial do Totem
def construir_tela_inicial():
    frame_marca = ctk.CTkFrame(master=frame_lateral, fg_color=COR_BARRA_TOPO, height=140, corner_radius=0)
    frame_marca.pack(fill="x", side="top")
    frame_marca.pack_propagate(False)

    lbl_logo = ctk.CTkLabel(master=frame_marca, text="🏥  ComuniCare", font=("Helvetica", 34, "bold"), text_color="#FFFFFF")
    lbl_logo.pack(expand=True)

    subtitulo = ctk.CTkLabel(
        master=frame_lateral, text="Bem-vindo ao atendimento\ninteligente do Hospital", 
        font=("Helvetica", 22, "bold"), text_color=COR_TEXTO_PRINCIPAL, justify="center"
    )
    subtitulo.pack(pady=(50, 10))

    lbl_triagem = ctk.CTkLabel(master=frame_lateral, text="Sua triagem começa aqui.", font=("Helvetica", 18), text_color=COR_TEXTO_SECUNDARIO)
    lbl_triagem.pack(pady=(0, 40))

    texto_direto = ctk.CTkLabel(master=frame_lateral, text="Clique abaixo para iniciar sua identificação", font=("Helvetica", 15, "bold"), text_color=COR_TEXTO_PRINCIPAL)
    texto_direto.pack(pady=(0, 25))

    botao_iniciar = ctk.CTkButton(
        master=frame_lateral, text="▶  INICIAR ATENDIMENTO", font=("Helvetica", 20, "bold"),
        fg_color=("#10B981", "#059669"), hover_color=("#059669", "#047857"), text_color="white", corner_radius=16, width=440, height=75,
        command=ir_para_login
    )
    botao_iniciar.pack(pady=(0, 20))

    def alternar_contraste():
        if ctk.get_appearance_mode().lower() == "light":
            ctk.set_appearance_mode("dark")
        else:
            ctk.set_appearance_mode("light")

    def falar_boas_vindas():
        def rodar_voz():
            try:
                import pyttsx3
                engine = pyttsx3.init()
                engine.setProperty('rate', 165) 
                texto = "Bem-vindo ao atendimento inteligente do Hospital. Clique no botão verde no centro da tela para iniciar sua identificação."
                engine.say(texto)
                engine.runAndWait()
            except Exception as e:
                print(f"Erro no áudio: {e}")
        threading.Thread(target=rodar_voz, daemon=True).start()

    frame_acessibilidade = ctk.CTkFrame(master=frame_lateral, fg_color=COR_CONTAINER_ACESSIBILIDADE, corner_radius=20, height=85)
    frame_acessibilidade.pack(side="bottom", fill="x", padx=25, pady=30)
    frame_acessibilidade.pack_propagate(False)

    lbl_acessivel = ctk.CTkLabel(master=frame_acessibilidade, text="Acessibilidade:", font=("Helvetica", 14, "bold"), text_color=COR_TEXTO_PRINCIPAL)
    lbl_acessivel.pack(side="left", padx=(20, 10), pady=25)

    btn_voz = ctk.CTkButton(
        master=frame_acessibilidade, text="🔊  Ouvir Tela", font=("Helvetica", 12, "bold"), 
        fg_color=("#1A365D", "#2D3748"), hover_color=("#2A4D7C", "#4A5568"), text_color="white", width=130, height=44, corner_radius=12,
        command=falar_boas_vindas
    )
    btn_voz.pack(side="left", padx=6, pady=20)

    btn_alto_contraste = ctk.CTkButton(
        master=frame_acessibilidade, text="👁️  Cores", font=("Helvetica", 12, "bold"), 
        fg_color=("#1A365D", "#2D3748"), hover_color=("#2A4D7C", "#4A5568"), text_color="white", width=130, height=44, corner_radius=12,
        command=alternar_contraste
    )
    btn_alto_contraste.pack(side="left", padx=6, pady=20)

def voltar_inicio():
    for widget in frame_lateral.winfo_children():
        widget.destroy()
    construir_tela_inicial()

# Tela de digitação do CPF com Teclado Numérico 
def ir_para_login():
    for widget in frame_lateral.winfo_children():
        widget.destroy()

    frame_marca_login = ctk.CTkFrame(master=frame_lateral, fg_color=COR_BARRA_TOPO, height=100, corner_radius=0)
    frame_marca_login.place(x=0, y=0, relwidth=1)
    
    lbl_logo_login = ctk.CTkLabel(master=frame_marca_login, text="🏥  Identificação", font=("Helvetica", 26, "bold"), text_color="#FFFFFF")
    lbl_logo_login.pack(expand=True)

    lbl_instrucao = ctk.CTkLabel(master=frame_lateral, text="Digite seu CPF abaixo:", font=("Helvetica", 20, "bold"), text_color=COR_TEXTO_PRINCIPAL)
    lbl_instrucao.place(relx=0.5, rely=0.18, anchor="center")

    global entrada_cpf
    entrada_cpf = ctk.CTkEntry(
        master=frame_lateral, placeholder_text="000.000.000-00", width=440, height=55, 
        font=("Helvetica", 24, "bold"), justify="center", fg_color=COR_BOTAO_PADRAO_BG, text_color=COR_TEXTO_PRINCIPAL, corner_radius=12
    )
    entrada_cpf.place(relx=0.5, rely=0.26, anchor="center")
    entrada_cpf.bind("<KeyRelease>", formata_cpf)

    frame_teclado = ctk.CTkFrame(master=frame_lateral, fg_color="transparent")
    frame_teclado.place(relx=0.5, rely=0.58, anchor="center")

    botoes = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '⌫', '0', 'Limpar']
    linha = 0
    coluna = 0
    for texto in botoes:
        if texto == '⌫':
            cmd = apaga_num
            cor = ("#E53E3E", "#9B1C1C")
            cor_hover = "#C53030"
            txt_cor = "#FFFFFF"
        elif texto == 'Limpar':
            cmd = lambda: entrada_cpf.delete(0, ctk.END)
            cor = ("#718096", "#4A5568")
            cor_hover = "#4A5568"
            txt_cor = "#FFFFFF"
        else:
            cmd = lambda x=texto: digita_num(x)
            cor = COR_BOTAO_PADRAO_BG
            cor_hover = COR_BOTAO_PADRAO_HOVER
            txt_cor = COR_BOTAO_PADRAO_TXT

        btn = ctk.CTkButton(
            master=frame_teclado, text=texto, font=("Helvetica", 22, "bold"),
            width=130, height=54, fg_color=cor, hover_color=cor_hover, text_color=txt_cor,
            corner_radius=12, command=cmd
        )
        btn.grid(row=linha, column=coluna, padx=8, pady=8)
        coluna += 1
        if coluna > 2:
            coluna = 0
            linha += 1

    btn_avancar = ctk.CTkButton(
        master=frame_lateral, text="Confirmar CPF  ✔", font=("Helvetica", 20, "bold"),
        fg_color=("#10B981", "#059669"), hover_color=("#059669", "#047857"), text_color="white", width=440, height=65, corner_radius=16,
        command=verificar_cpf
    )
    btn_avancar.place(relx=0.5, rely=0.86, anchor="center")

    btn_voltar = ctk.CTkButton(
        master=frame_lateral, text="Voltar ao Início", font=("Helvetica", 14, "bold"),
        fg_color="transparent", hover_color=COR_BOTAO_PADRAO_HOVER, text_color=COR_TEXTO_SECUNDARIO, width=440, height=40,
        corner_radius=12, command=voltar_inicio
    )
    btn_voltar.place(relx=0.5, rely=0.94, anchor="center")

# Formulário de primeiro cadastro
def ir_para_cadastro():
    for widget in frame_lateral.winfo_children():
        widget.destroy()
        
    frame_marca_cad = ctk.CTkFrame(master=frame_lateral, fg_color=COR_BARRA_TOPO, height=90, corner_radius=0)
    frame_marca_cad.place(x=0, y=0, relwidth=1)
    
    lbl_titulo_cad = ctk.CTkLabel(master=frame_marca_cad, text="🏥  Novo Cadastro", font=("Helvetica", 24, "bold"), text_color="#FFFFFF")
    lbl_titulo_cad.pack(expand=True)
    
    campos = [
        {"label": "Nome Completo:", "placeholder": "Digite seu nome", "type": "text"},
        {"label": "CPF:", "placeholder": "000.000.000-00", "type": "cpf"},
        {"label": "Data de Nascimento:", "placeholder": "DD/MM/AAAA", "type": "data"},
        {"label": "O que está sentindo? (Sintomas):", "placeholder": "Ex: Dor de cabeça, febre...", "type": "text"},
        {"label": "Possui alguma alergia?:", "placeholder": "Ex: Dipirona, nenhuma...", "type": "text"}
    ]
    
    pos_y = 0.15 
    global entrada_data, entradas_cadastro
    entradas_cadastro = {}
    
    for campo in campos:
        lbl = ctk.CTkLabel(master=frame_lateral, text=campo["label"], font=("Helvetica", 15, "bold"), text_color=COR_TEXTO_PRINCIPAL)
        lbl.place(relx=0.09, rely=pos_y, anchor="w")
        
        entry = ctk.CTkEntry(
            master=frame_lateral, placeholder_text=campo["placeholder"], width=440, height=46, 
            font=("Helvetica", 16), fg_color=COR_BOTAO_PADRAO_BG, text_color=COR_TEXTO_PRINCIPAL, corner_radius=10
        )
        entry.place(relx=0.5, rely=pos_y + 0.04, anchor="center")
        
        entradas_cadastro[campo["label"]] = entry
        
        if campo["type"] == "data":
            entrada_data = entry
            entrada_data.bind("<KeyRelease>", formata_data)
        elif campo["type"] == "cpf":
            entry.bind("<KeyRelease>", lambda event, ent=entry: formata_cpf_generico(ent))
            
        pos_y += 0.11
        
    btn_salvar = ctk.CTkButton(
        master=frame_lateral, text="Salvar e Continuar  ✔", font=("Helvetica", 18, "bold"),
        fg_color=("#10B981", "#059669"), hover_color=("#059669", "#047857"), text_color="white", width=440, height=60, corner_radius=16,
        command=finalizar_cadastro
    )
    btn_salvar.place(relx=0.5, rely=0.84, anchor="center")

    btn_voltar = ctk.CTkButton(
        master=frame_lateral, text="Voltar", font=("Helvetica", 14, "bold"),
        fg_color="transparent", hover_color=COR_BOTAO_PADRAO_HOVER, text_color=COR_TEXTO_SECUNDARIO, width=440, height=35,
        corner_radius=12, command=ir_para_login
    )
    btn_voltar.place(relx=0.5, rely=0.93, anchor="center")

# Protocolo vermelho da triagem Manchester
def mostrar_tela_emergencia(nome_paciente):
    for widget in frame_lateral.winfo_children():
        widget.destroy()

    frame_emergencia = ctk.CTkFrame(master=frame_lateral, fg_color=("#E53E3E", "#9B1C1C"), height=120, corner_radius=0)
    frame_emergencia.pack(fill="x", side="top")
    frame_emergencia.pack_propagate(False)

    lbl_tit_emergencia = ctk.CTkLabel(master=frame_emergencia, text="🚨  PROTOCOLO CRÍTICO", font=("Helvetica", 26, "bold"), text_color="#FFFFFF")
    lbl_tit_emergencia.pack(expand=True)

    lbl_atencao = ctk.CTkLabel(master=frame_lateral, text=f"Olá, {nome_paciente.split()[0]}!", font=("Helvetica", 24, "bold"), text_color=("#E53E3E", "#FC8181"))
    lbl_atencao.pack(pady=(40, 5))

    lbl_aviso_grave = ctk.CTkLabel(
        master=frame_lateral, text="Com base nos seus sintomas,\nvocê foi classificado com risco alto.", 
        font=("Helvetica", 18, "bold"), text_color=COR_TEXTO_PRINCIPAL, justify="center"
    )
    lbl_aviso_grave.pack(pady=(10, 30))

    frame_box_alerta = ctk.CTkFrame(master=frame_lateral, fg_color=("#FEE2E2", "#7F1D1D"), border_width=2, border_color=("#EF4444", "#F87171"), corner_radius=16)
    frame_box_alerta.pack(padx=30, fill="x", pady=10)

    lbl_direcionamento = ctk.CTkLabel(
        master=frame_box_alerta,
        text="Por favor, dirija-se IMEDIATAMENTE ao\nbalcão de enfermagem ou fale com um\nfuncionário agora mesmo.\n\nSua triagem já foi enviada à equipe.",
        font=("Helvetica", 16, "bold"), text_color=("#991B1B", "#FEE2E2"), justify="center"
    )
    lbl_direcionamento.pack(padx=20, pady=25)

    btn_entendido = ctk.CTkButton(
        master=frame_lateral, text="Entendido, ir ao Balcão", font=("Helvetica", 18, "bold"),
        fg_color=("#EF4444", "#DC2626"), hover_color=("#DC2626", "#991B1B"), text_color="white", width=440, height=65, corner_radius=16,
        command=voltar_inicio
    )
    btn_entendido.pack(side="bottom", pady=40)

# Fluxo para pacientes com consultas agendadas via app/site
def mostrar_tela_agendado_encontrado(nome_paciente, especialidade, medico, horario):
    for widget in frame_lateral.winfo_children():
        widget.destroy()

    frame_marca_ag = ctk.CTkFrame(master=frame_lateral, fg_color=COR_BARRA_TOPO, height=100, corner_radius=0)
    frame_marca_ag.pack(fill="x", side="top")
    
    lbl_logo_ag = ctk.CTkLabel(master=frame_marca_ag, text="🗓️  Consulta Agendada", font=("Helvetica", 24, "bold"), text_color="#FFFFFF")
    lbl_logo_ag.pack(expand=True, pady=30)

    lbl_boas_vindas = ctk.CTkLabel(master=frame_lateral, text=f"Olá, {nome_paciente.split()[0]}!", font=("Helvetica", 22, "bold"), text_color=COR_TEXTO_PRINCIPAL)
    lbl_boas_vindas.pack(pady=(30, 5))

    lbl_msg = ctk.CTkLabel(master=frame_lateral, text="Identificamos um agendamento para hoje:", font=("Helvetica", 15), text_color=COR_TEXTO_SECUNDARIO)
    lbl_msg.pack(pady=(0, 20))

    frame_detalhes = ctk.CTkFrame(master=frame_lateral, fg_color=COR_BOTAO_PADRAO_BG, border_width=1, border_color=COR_CONTAINER_ACESSIBILIDADE, corner_radius=16)
    frame_detalhes.pack(padx=30, fill="x", pady=10)

    txt_detalhes = f"🔹 Especialidade: {especialidade}\n\n🔹 Médico: {medico}\n\n🔹 Horário Marcado: {horario}h"
    lbl_corpo_detalhes = ctk.CTkLabel(master=frame_detalhes, text=txt_detalhes, font=("Helvetica", 16, "bold"), text_color=COR_TEXTO_PRINCIPAL, justify="left")
    lbl_corpo_detalhes.pack(padx=25, pady=25)

    btn_confirmar_ag = ctk.CTkButton(
        master=frame_lateral, text="Confirmar Presença e Gerar Senha", font=("Helvetica", 18, "bold"),
        fg_color=("#10B981", "#059669"), hover_color=("#059669", "#047857"), text_color="white", width=440, height=65, corner_radius=16,
        command=lambda: emitir_senha_final(nome_paciente, tipo="agendado")
    )
    btn_confirmar_ag.pack(pady=(40, 10))

# Tela de Seleção de Serviços Médicos baseada nas diretrizes completas de UX (Clique cobre o Card inteiro)
def mostrar_tela_opcoes_consulta(nome_paciente):
    for widget in frame_lateral.winfo_children():
        widget.destroy()

    frame_marca_opc = ctk.CTkFrame(master=frame_lateral, fg_color=COR_BARRA_TOPO, height=100, corner_radius=0)
    frame_marca_opc.pack(fill="x", side="top")
    
    lbl_logo_opc = ctk.CTkLabel(master=frame_marca_opc, text="📋  Botões de Ação", font=("Helvetica", 24, "bold"), text_color="#FFFFFF")
    lbl_logo_opc.pack(expand=True, pady=30)

    lbl_msg = ctk.CTkLabel(
        master=frame_lateral, text="Selecione o serviço pretendido abaixo:", 
        font=("Helvetica", 16, "bold"), text_color=COR_TEXTO_PRINCIPAL, justify="center"
    )
    lbl_msg.pack(pady=(25, 15))

    # Botão 1: Emergência / Pronto Socorro (Vermelho Destacado)
    btn_emergencia = ctk.CTkButton(
        master=frame_lateral, text="🔴  Emergência / Pronto Socorro", font=("Helvetica", 16, "bold"),
        fg_color=("#E53E3E", "#9B1C1C"), text_color="white", hover_color=("#C53030", "#7F1D1D"),
        width=440, height=65, corner_radius=14,
        command=lambda: emitir_senha_final(nome_paciente, tipo="urgente")
    )
    btn_emergencia.pack(pady=10)

    # Botão 2: Consulta Agendada (Azul Padrão)
    btn_agendada = ctk.CTkButton(
        master=frame_lateral, text="🗓️  Consulta Agendada", font=("Helvetica", 16, "bold"),
        fg_color=COR_BOTAO_PADRAO_BG, text_color=COR_TEXTO_PRINCIPAL, hover_color=COR_BOTAO_PADRAO_HOVER,
        border_width=1, border_color=COR_TEXTO_PRINCIPAL, width=440, height=65, corner_radius=14,
        command=lambda: emitir_senha_final(nome_paciente, tipo="agendado")
    )
    btn_agendada.pack(pady=10)

    # Botão 3: Exames de Laboratório (Verde Hospitalar)
    btn_exames = ctk.CTkButton(
        master=frame_lateral, text="🧪  Exames de Laboratório", font=("Helvetica", 16, "bold"),
        fg_color=COR_BOTAO_PADRAO_BG, text_color=COR_TEXTO_PRINCIPAL, hover_color=COR_BOTAO_PADRAO_HOVER,
        border_width=1, border_color=COR_TEXTO_PRINCIPAL, width=440, height=65, corner_radius=14,
        command=lambda: emitir_senha_final(nome_paciente, tipo="normal")
    )
    btn_exames.pack(pady=10)

    # Botão 4: Outros Serviços (Roxo)
    btn_outros = ctk.CTkButton(
        master=frame_lateral, text="🩺  Outros Serviços", font=("Helvetica", 16, "bold"),
        fg_color=COR_BOTAO_PADRAO_BG, text_color=COR_TEXTO_PRINCIPAL, hover_color=COR_BOTAO_PADRAO_HOVER,
        border_width=1, border_color=COR_TEXTO_PRINCIPAL, width=440, height=65, corner_radius=14,
        command=lambda: emitir_senha_final(nome_paciente, tipo="normal")
    )
    btn_outros.pack(pady=10)

# Impressão/Emissão de senhas preferenciais e normais
def emitir_senha_final(nome_paciente, tipo):
    global proxima_senha_normal, proxima_senha_agendado
    for widget in frame_lateral.winfo_children():
        widget.destroy()

    frame_marca_senha = ctk.CTkFrame(master=frame_lateral, fg_color=COR_BARRA_TOPO, height=120, corner_radius=0)
    frame_marca_senha.pack(fill="x", side="top")
    frame_marca_senha.pack_propagate(False)

    lbl_logo_senha = ctk.CTkLabel(master=frame_marca_senha, text="🏥  Senha Gerada", font=("Helvetica", 26, "bold"), text_color="#FFFFFF")
    lbl_logo_senha.pack(expand=True)

    lbl_cumprimento = ctk.CTkLabel(master=frame_lateral, text=f"Obrigado, {nome_paciente.split()[0]}!", font=("Helvetica", 22, "bold"), text_color=COR_TEXTO_PRINCIPAL)
    lbl_cumprimento.pack(pady=(40, 5))

    lbl_infos = ctk.CTkLabel(master=frame_lateral, text="Seu atendimento foi confirmado.\nSua senha para chamada é:", font=("Helvetica", 15), text_color=COR_TEXTO_SECUNDARIO)
    lbl_infos.pack(pady=(5, 20))

    if tipo == "urgente":
        num_senha_formatado = f"EMERG - {proxima_senha_normal:03d}"
        box_cor_bg = ("#FEE2E2", "#7F1D1D")
        box_cor_txt = ("#991B1B", "#FEE2E2")
    elif tipo == "agendado":
        num_senha_formatado = f"AG - {proxima_senha_agendado:03d}"
        proxima_senha_agendado += 1
        box_cor_bg = ("#DBEAFE", "#1E3A8A") 
        box_cor_txt = ("#1E40AF", "#93C5FD")
    else:
        num_senha_formatado = f"N - {proxima_senha_normal:03d}"
        proxima_senha_normal += 1
        box_cor_bg = ("#D1FAE5", "#064E3B") 
        box_cor_txt = ("#065F46", "#6EE7B7")

    lbl_senha_gigante = ctk.CTkLabel(
        master=frame_lateral, text=num_senha_formatado, 
        font=("Helvetica", 54, "bold"), text_color=("#10B981", "#34D399")
    )
    lbl_senha_gigante.pack(pady=20)

    frame_aviso_espera = ctk.CTkFrame(master=frame_lateral, fg_color=box_cor_bg, corner_radius=12, height=70)
    frame_aviso_espera.pack(padx=40, fill="x", pady=20)
    frame_aviso_espera.pack_propagate(False)

    lbl_espera = ctk.CTkLabel(
        master=frame_aviso_espera, text="Aguarde na sala de espera.\nSua senha aparecerá no painel principal.", 
        font=("Helvetica", 14, "bold"), text_color=box_cor_txt
    )
    lbl_espera.pack(expand=True)

    btn_concluir = ctk.CTkButton(
        master=frame_lateral, text="Concluir Atendimento", font=("Helvetica", 18, "bold"),
        fg_color=("#10B981", "#059669"), hover_color=("#059669", "#047857"), text_color="white", width=440, height=65, corner_radius=16,
        command=voltar_inicio
    )
    btn_concluir.pack(side="bottom", pady=40)

if __name__ == "__main__":
    construir_tela_inicial()
    janela.mainloop()