# Fair Duel — Documentação Técnica

[English](DEVELOPMENT.md)

## Plataforma

- Sony PlayStation
- NTSC-U / USA
- Serial: SLUS-01411

## Ferramentas utilizadas

- Python 3
- GNU MIPS Binutils
- Debugger do DuckStation
- xdelta3
- Git
- Linux

## Implementação técnica

### Fusões

Sete tabelas de fusão do arquivo WA_MRG.MRG
foram modificadas.

Os ponteiros de consulta das receitas de fusão
foram zerados para desabilitar as fusões de monstros.

As tabelas originais dos decks dos adversários
foram preservadas.

### Recompensas

A rotina de recompensas foi ampliada para sortear
cinco cartas utilizando o mecanismo original
de seleção por pesos de probabilidade.

As recompensas são armazenadas antes da exibição
da tela de resultados.

O jogador pode navegar entre as cartas utilizando
os direcionais para cima e para baixo.

A entrega utiliza a rotina original do inventário.

### Progressão

117 tabelas de recompensa de 39 duelistas
foram rebalanceadas.

Cada tabela contém 722 entradas e possui peso
total de probabilidade igual a 2048.

Todas as 722 cartas estão disponíveis por recompensas.

A progressão foi planejada para compensar
a remoção das fusões de monstros.

### Comportamento da CPU

O limite de cartas candidatas à mão da CPU
foi reduzido para cinco em todos os 39 duelistas.

Os demais parâmetros dos adversários e suas
rotinas originais de decisão foram preservados.

As rotinas originais de preparação e embaralhamento
dos decks não foram substituídas.

A eliminação completa do acesso a informações
ocultas ainda necessita de investigação adicional.

### Star Chips

As recompensas monetárias foram ajustadas:

- S: 100
- A: 75
- B: 50
- C: 25
- D: 10

O sistema original de classificação foi preservado.

### Gerenciamento de memória

Uma região de 256 bytes foi reservada para
dados personalizados e rotinas adicionais em MIPS.

O início do heap foi ajustado.

### Assinatura do projeto

Assinatura: sol&cris

Offset no executável: 0x000EEF28

A assinatura está armazenada no executável em disco.

## Construção da imagem

A imagem utiliza setores brutos de 2352 bytes.

Os setores Mode 2 Form 1 modificados possuem
seus códigos EDC e ECC recalculados.

A imagem original é preservada.

## Personalização

A ferramenta aceita arquivos de configuração JSON.

Consulte:

- config/default.json
- config/challenge-example.json

Parâmetros disponíveis:

- cpu_hand_size
- duelist_overrides
- star_chips

Utilize --dry-run para verificar alterações
sem gerar uma nova imagem.

A configuração oficial foi validada sem alterações.

A configuração de exemplo modificou somente
os oito bytes de dados esperados em dois setores.

## Scripts de desenvolvimento

O diretório tools contém os scripts originais
de desenvolvimento e versões experimentais.

Alguns scripts dependem de arquivos extraídos
localmente e versões intermediárias do projeto.

Ainda não constituem um sistema automatizado
e independente de construção completa.

Nenhum arquivo proprietário do jogo está incluído.

## Validação

- Reconstrução por xdelta: idêntica byte a byte.
- Entrega das cinco cartas: testada.
- Navegação das recompensas: testada.
- Persistência no Memory Card: testada.
- Save states na mesma versão: testados.
- Star Chips S, A, B e C: testados em gameplay.
- Star Chips rank D: validação individual pendente.
- CPU: testes preliminares de gameplay e debugger.
- Campanha completa: validação pendente.
- Console físico: validação pendente.

## Colaboradores

Cristóvão Belmonte (Cris) e Sol (ChatGPT).

sol&cris — 2026
