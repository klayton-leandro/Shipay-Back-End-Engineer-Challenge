# Questão 7 - Design Patterns para Normalização de Serviços de Terceiros

## A Pergunta

> Qual ou quais Padrões de Projeto/Design Patterns você utilizaria para normalizar serviços de terceiros (tornar múltiplas interfaces de diferentes fornecedores uniforme), por exemplo serviços de disparos de e-mails, ou então disparos de SMS?

---

## Minha Escolha: Adapter Pattern

Pra ser bem sincero, quando li essa pergunta a primeira coisa que me veio na cabeça foi o **Adapter Pattern**. E não foi por acaso — na minha experiência, ele é disparado o pattern mais prático pra esse tipo de situação.

### Por que o Adapter?

O principal motivo é a **simplicidade e flexibilidade** que ele traz. Imagina o cenário: você tem um sistema funcionando com o provedor X de SMS, aí do nada o comercial fecha parceria com o provedor Y que é mais barato. Com o Adapter, você não precisa sair refatorando o sistema inteiro. Você só cria um novo adapter que "traduz" a interface do provedor Y pro formato que seu sistema já espera.

É tipo um adaptador de tomada mesmo — você não muda a tomada da parede nem o plugue do aparelho, você só coloca algo no meio que faz os dois conversarem.

### Na Prática

Digamos que temos três provedores de e-mail: SendGrid, AWS SES e Mailgun. Cada um tem sua própria SDK, seus próprios métodos, parâmetros diferentes... uma bagunça. 

Com o Adapter, eu defino uma interface única pro meu sistema:

```
- enviar(destinatario, assunto, corpo)
- enviarComAnexo(destinatario, assunto, corpo, anexos)
```

E aí cada adapter implementa essa interface fazendo a "tradução" pra SDK específica do provedor. O resto do sistema nem sabe qual provedor tá sendo usado — ele só chama `enviar()` e pronto.

### O Que Me Fez Escolher

Honestamente, alguns pontos pesaram bastante:

1. **Manutenção** — Quando precisa trocar de provedor ou adicionar um novo, a mudança fica isolada. Não tem aquele medo de mexer em algo e quebrar outra coisa.

2. **Código legado** — Já peguei muito projeto onde tinham chamadas diretas pra SDK de terceiros espalhadas pelo código todo. Com Adapter, você consegue ir migrando aos poucos sem ter que parar tudo.

3. **Testes** — Fica muito mais fácil mockar nos testes. Ao invés de ter que simular a API do SendGrid, você só mocka seu adapter.

4. **Time** — Quando entra alguém novo no time, a pessoa não precisa conhecer as peculiaridades de cada provedor. Ela aprende a interface do sistema e tá resolvido.

### Outros Patterns que Considerei

Também pensei no **Facade**, mas ele é mais pra simplificar uma interface complexa de um sistema só. O **Strategy** até caberia, mas ele é mais voltado pra trocar algoritmos/comportamentos em runtime. O Adapter encaixa melhor porque o foco é justamente adaptar interfaces incompatíveis.

Poderia usar uma combinação também — tipo Adapter + Factory pra instanciar o adapter correto baseado em configuração. Mas o core da solução continua sendo o Adapter.

---

## Conclusão

No fim das contas, o Adapter Pattern resolve exatamente o problema proposto: pegar várias interfaces diferentes (SendGrid, Twilio, AWS SNS, whatever) e fazer todas parecerem iguais pro resto do sistema. 

É um pattern simples, todo mundo conhece, fácil de explicar pro time e principalmente — funciona. Não precisa inventar moda.
