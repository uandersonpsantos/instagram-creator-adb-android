# 🤖 Instagram Account Creator - Automatizador Multi-Dispositivo

> ⚠️ **Aviso:** Este projeto é **apenas para fins educacionais e de estudo**. O uso indevido para violar os Termos de Serviço do Instagram é de total responsabilidade do usuário. **Não me responsabilizo pelo uso indevido deste software.**

---

## 📋 Visão Geral

Bot automatizado para criação de contas no Instagram utilizando dispositivos Android (emuladores ou dispositivos físicos). O sistema opera de forma **totalmente automatizada**, combinando automação de interface (UI Automator) com chamadas de API web para configuração completa do perfil.

---

## ✨ Funcionalidades

### 📱 Criação de Contas via App Android
- Automação completa do fluxo de cadastro do Instagram para Android
- Geração de identidade falsa (nome, idade, email) via **Faker**
- Preenchimento automático de formulários de registro
- Inserção de código de verificação por email (interação manual no prompt)
- Criação de senha aleatória segura
- Geração inteligente de username com fallbacks e variações (leet speak)
- Aceitação automática dos Termos de Serviço

### 🖥️ Controle Multi-Dispositivo
- Suporte a **múltiplos dispositivos simultâneos** usando `ThreadPoolExecutor`
- Integração com **LDPlayer** via `dnconsole` para gerenciamento de emuladores
- **Rotação automática** de dados do dispositivo (IMEI, IMSI, Android ID, MAC, Manufacturer, Model)
- Descoberta automática de dispositivos compatíveis com Instagram instalado
- Processamento em lotes (batches) paralelos

### 🎨 Montagem da Conta via API
- **Upload de foto de perfil** a partir de imagens locais
- **Definição de biografia** gerada automaticamente com templates femininos em português
- **Ativação de 2FA (Autenticação de Dois Fatores)** via API web
- Geração e salvamento da chave secreta TOTP para cada conta

### 🛡️ Tratamento de Bloqueios
- Detecção de bloqueios por restrição de atividade
- Identificação de checkpoint ("Confirme que você é humano")
- Tratamento de timeouts globais com screenshots
- Reconexão automática e re-tentativas

---

## 🏗️ Como Funciona

O fluxo completo de criação de conta segue estas etapas:

```
1. Rotação de dados do emulador (IMEI, Android ID, etc.)
2. Conexão ADB ao dispositivo
3. Limpeza de dados do app Instagram
4. Concessão de permissões do app
5. Abertura do Instagram
6. Fluxo de cadastro automatizado via UI:
   └─ Tela inicial → "Criar nova conta"
   └─ "Cadastrar-se com o email"
   └─ Inserção de email (input manual)
   └─ Código de verificação (input manual)
   └─ Criação de senha
   └─ Pular data de nascimento
   └─ Idade (gerada aleatoriamente: 20-42)
   └─ Nome completo
   └─ Geração de username
   └─ Aceitar Termos
7. Validação pós-cadastro
8. Ativação de 2FA via API web
9. Upload de foto e atualização de biografia via API
10. Salvamento da conta (2FA secret, username, senha)
```

---

## 🛠️ Tecnologias Utilizadas

| Tecnologia | Finalidade |
|---|---|
| **Python 3** | Linguagem principal |
| **uiautomator2** | Automação de interface Android |
| **ADB (Android Debug Bridge)** | Conexão e gerenciamento de dispositivos |
| **LDPlayer** | Emulador Android com suporte a múltiplas instâncias |
| **curl_cffi** | HTTP requests com impersonação de navegador |
| **Instagram GraphQL API** | Comunicação web com os servidores do Instagram |
| **PyNaCl / Cryptography** | Criptografia de senha para login via web |
| **PyOTP** | Geração e validação de códigos TOTP (2FA) |
| **Faker** | Geração de dados falsos realistas (nome, identidade) |
| **concurrent.futures** | Execução paralela em múltiplos dispositivos |
| **lxml / Pillow** | Processamento auxiliar |

---

## 📦 Instalação

```bash
# Clone o repositório
git clone https://github.com/uandersonpsantos/instagram-creator-adb-android.git
cd instagram-account-creator

# Instale as dependências
pip install -r requirements.txt

# Configure os emuladores (LDPlayer)
# Edite storage/config/settings.py com:
#   - DNCONSOLE_PATH: caminho do dnconsole.exe do LDPlayer
#   - EMULATOR_COUNT: quantidade de emuladores
```

---

## ⚙️ Configuração

Edite o arquivo `storage/config/settings.py`:

```python
DNCONSOLE_PATH = r"D:\LDPlayer\LDPlayer9\dnconsole.exe"  # Caminho do dnconsole
EMULATOR_COUNT = 1        # Número de emuladores
ROTATION_BATCH = 20       # Rotação a cada N contas
GLOBAL_FLOW_TIMEOUT = 240 # Timeout máximo por conta (segundos)
```

Coloque imagens para foto de perfil em `storage/imagens/` (suporta: `.jpg`, `.jpeg`, `.png`, `.webp`).

Configure os tokens de email em `storage/config/outlooks.txt` (se aplicável).

---

## 🚀 Como Usar

```bash
python main.py
```

Durante a execução:
- O bot solicitará **email** para cada conta sendo criada
- Após o envio do código de verificação pelo Instagram, o bot solicitará o **código de confirmação**
- O bot processará automaticamente todas as etapas restantes
- Contas criadas serão salvas em `contas.txt` no formato:
  ```
  chave_2fa_secreta
  username
  senha
  ```

---

## 📁 Estrutura do Projeto

```
Adb/
├── main.py                              # Ponto de entrada
├── requirements.txt                     # Dependências
├── contas.txt                           # Contas criadas (output)
├── storage/
│   ├── app/
│   │   ├── external/
│   │   │   └── uiautomator_client.py    # Cliente UI Automator
│   │   ├── services/
│   │   │   ├── account_service.py       # Orquestrador multi-dispositivo
│   │   │   ├── instagram_service.py     # Automação do fluxo de cadastro
│   │   │   ├── instagram_api_service.py # Serviço de API (2FA)
│   │   │   └── instagram_web_api_service.py  # API web Instagram
│   │   └── utils/
│   │       └── logger.py                # Logger
│   ├── config/
│   │   ├── settings.py                  # Configurações globais
│   │   ├── outlooks.txt                 # Contas de email
│   │   └── tokens/                      # Tokens de acesso
│   └── imagens/                         # Imagens para foto de perfil
```

---

## ⚖️ Aviso Legal

Este software foi desenvolvido **exclusivamente para fins educacionais**, visando o estudo de:
- Automação de interface Android com Python
- Engenharia reversa de APIs web
- Gerenciamento de múltiplos dispositivos via ADB
- Conceitos de segurança como autenticação de dois fatores

**O uso deste software para criar contas falsas, spam, ou qualquer atividade que viole os Termos de Serviço do Instagram é proibido.** O autor não se responsabiliza por qualquer dano, bloqueio, banimento ou consequência legal decorrente do uso indevido deste software.

---

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.
