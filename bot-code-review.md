# Code Review - Bot de Exportação de Usuários

Ref: [bot/bot.py](https://github.com/shipay-pag/tech-challenges/blob/master/back_end/waimea/bot/bot.py)

---

## 1. Credenciais hardcoded no código

**Linha 19:**
```python
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql+psycopg2://postgres:123mudar@127.0.0.1:5432/bot_db'
```

A string de conexão com usuário e senha está direto no código. Isso é um problema sério de segurança, especialmente se o código for commitado em um repositório. A senha `123mudar` é fraca e exposta.

**Sugestão:** usar variáveis de ambiente:
```python
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
```

---

## 2. Exposição de senhas no export

**Linhas 67-68:**
```python
print('Password: {0}'.format(order[3]))
worksheet.write('D{0}'.format(index),order[3])
```

O bot está exportando a coluna `password` para o arquivo Excel e imprimindo no console. Mesmo que seja um hash, isso é uma má prática. Senhas não devem ser exportadas ou logadas.

**Sugestão:** remover a coluna password do SELECT e do export.

---

## 3. SELECT * é uma má prática

**Linha 50:**
```python
orders = db.session.execute('SELECT * FROM users;')
```

Usar `SELECT *` traz problemas:
- Se alguém adicionar uma coluna na tabela, o código pode quebrar
- Traz dados desnecessários (como password)
- Dificulta manutenção

**Sugestão:** especificar as colunas explicitamente:
```python
orders = db.session.execute('SELECT id, name, email, role_id, created_at, updated_at FROM users;')
```

---

## 4. Caminho de configuração hardcoded

**Linha 22:**
```python
config.read('/tmp/bot/settings/config.ini')
```

Caminho absoluto fixo no código. Se o bot rodar em outro ambiente ou container, vai falhar.

**Sugestão:** usar variável de ambiente ou caminho relativo:
```python
config_path = os.getenv('BOT_CONFIG_PATH', './config.ini')
config.read(config_path)
```

---

## 5. Scheduler não está passando a função corretamente

**Linha 27:**
```python
task1_instance = scheduler.add_job(task1(db), 'interval', id='task1_job', minutes=var1)
```

Aqui tem um bug: `task1(db)` está sendo **executado** imediatamente ao invés de ser passado como referência. O correto seria passar a função e os argumentos separados.

**Sugestão:**
```python
task1_instance = scheduler.add_job(task1, 'interval', id='task1_job', minutes=var1, args=[db])
```

---

## 6. Arquivo gerado no diretório de execução

**Linha 45:**
```python
file_path = os.path.join(os.path.curdir, file_name)
```

O arquivo é salvo no diretório atual, que pode variar dependendo de onde o script é executado. Não há controle sobre onde os arquivos vão parar.

**Sugestão:** usar um diretório configurável:
```python
output_dir = os.getenv('BOT_OUTPUT_DIR', '/tmp/exports')
os.makedirs(output_dir, exist_ok=True)
file_path = os.path.join(output_dir, file_name)
```

---

## 7. Falta tratamento de erros na task

A função `task1` não tem nenhum try/except. Se der erro na conexão com o banco ou na escrita do arquivo, o scheduler pode travar ou parar de funcionar.

**Sugestão:**
```python
def task1(db):
    try:
        # código existente
    except Exception as e:
        app.logger.error(f'Erro na execução da task1: {e}')
```

---

## 8. Variável com nome genérico

**Linha 24:**
```python
var1 = int(config.get('scheduler','IntervalInMinutes'))
```

O nome `var1` não diz nada sobre o que a variável representa.

**Sugestão:** usar nome descritivo:
```python
interval_minutes = int(config.get('scheduler', 'IntervalInMinutes'))
```

---

## 9. Variável `orders` com nome errado

**Linha 50:**
```python
orders = db.session.execute('SELECT * FROM users;')
```

A variável se chama `orders` mas está trazendo dados de `users`. Isso confunde quem for ler o código.

**Sugestão:** renomear para `users`:
```python
users = db.session.execute('SELECT id, name, email, role_id, created_at, updated_at FROM users;')
```

---

## 10. Falta de paginação para grandes volumes

Se a tabela `users` tiver milhões de registros, o bot vai tentar carregar tudo na memória de uma vez, o que pode causar problemas de performance ou crash.

**Sugestão:** implementar paginação ou usar cursor:
```python
offset = 0
batch_size = 1000
while True:
    users = db.session.execute(f'SELECT ... FROM users LIMIT {batch_size} OFFSET {offset}')
    if not users:
        break
    # processar batch
    offset += batch_size
```

---

## 11. Log level inadequado

**Linha 26:**
```python
app.logger.warning('Intervalo entre as execucoes do processo: {}'.format(var1))
```

Uma mensagem informativa está sendo logada como `warning`. Warning deveria ser usado pra alertar sobre problemas potenciais.

**Sugestão:**
```python
app.logger.info(f'Intervalo entre as execucoes do processo: {interval_minutes}')
```

---

## 12. Imports desorganizados

**Linhas 1-7:**
```python
import os, sys, traceback, logging, configparser
```

Múltiplos imports na mesma linha dificultam a leitura. O PEP8 recomenda um import por linha.

**Sugestão:**
```python
import os
import sys
import logging
import configparser
```

---

## 13. Falta de docstrings

Nenhuma função tem documentação. Dificulta entender o propósito de cada uma.

**Sugestão:**
```python
def task1(db):
    """
    Exporta dados da tabela users para um arquivo Excel.
    
    Args:
        db: instância do SQLAlchemy
    """
```

---

## 14. Arquivo de log com tamanho muito pequeno

**Linha 16:**
```python
handler = RotatingFileHandler('bot.log', maxBytes=10000, backupCount=1)
```

10KB é muito pouco pra um log. Vai rotacionar constantemente e perder histórico importante.

**Sugestão:** aumentar pra pelo menos 10MB:
```python
handler = RotatingFileHandler('bot.log', maxBytes=10*1024*1024, backupCount=5)
```

---

## 15. Falta limpeza dos arquivos exportados

Os arquivos Excel são criados mas nunca deletados. Com o tempo vai acumular arquivos no disco.

**Sugestão:** implementar rotação ou upload pra storage externo e deletar o arquivo local.

---

## Resumo

| Prioridade | Problema |
|------------|----------|
| Crítico | Credenciais hardcoded, Exposição de senhas |
| Alto | Bug no scheduler, SELECT *, Falta de tratamento de erro |
| Médio | Caminho de config fixo, Nomes de variáveis, Falta de paginação |
| Baixo | Log level, Imports, Docstrings |

Precisa corrigir pelo menos os itens críticos antes de ir pra produção.
