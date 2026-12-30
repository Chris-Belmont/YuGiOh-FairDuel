# Yu-Gi-Oh! Forbidden Memories — Fair Duel

**Um desafio justo. Deixe o coração das cartas decidir.**

[English](README.md)

## Sobre o projeto

Fair Duel é uma modificação não oficial, desenvolvida por fãs,
da versão norte-americana de Yu-Gi-Oh! Forbidden Memories
para PlayStation.

Nosso objetivo não é tornar o jogo fácil, mas oferecer uma
experiência mais justa, preservando sua identidade e estratégia.

## Principais alterações

- Fusões de monstros desabilitadas para ambos os duelistas.
- Cinco cartas como recompensa por vitória.
- Navegação entre as recompensas utilizando cima e baixo.
- Progressão das recompensas rebalanceada.
- Todas as 722 cartas disponíveis nas tabelas de recompensa.
- Decks originais dos adversários preservados.
- Sistema original de embaralhamento preservado.
- Limite de cinco cartas candidatas à mão da CPU.
- Recompensas de Star Chips rebalanceadas.
- Ferramenta de personalização.
- Código-fonte das ferramentas de desenvolvimento.
- Guias ilustrados de Guardian Stars e passwords.

## Recompensas de Star Chips

| Rank | Star Chips |
|------|-----------:|
| S | 100 |
| A | 75 |
| B | 50 |
| C | 25 |
| D | 10 |

## Instalação

É necessário possuir sua própria imagem compatível do jogo.

- Região: USA (NTSC-U)
- Serial: SLUS-01411
- Formato: BIN, 2352 bytes por setor

SHA256 da imagem original:

    6e22494a45bf50fa2d239cd3819a57163a5f9b91e0365babc3e101509b5c3a7c

Aplique o patch utilizando xdelta3:

    xdelta3 -d -s original.bin patches/FairDuel-v1.0.0-beta.xdelta FairDuel-v1.0.0-beta.bin

SHA256 esperado da imagem modificada:

    05253e0ee169514a52b54fe10e5819f648a0796ff9a7d7275283600b87892161

Crie um arquivo FairDuel-v1.0.0-beta.cue com o conteúdo:

    FILE "FairDuel-v1.0.0-beta.bin" BINARY
      TRACK 01 MODE2/2352
        INDEX 01 00:00:00

Abra o arquivo CUE no emulador.

## Personalização

Incentivamos a comunidade a desenvolver suas próprias
variações do Fair Duel.

A ferramenta permite personalizar:

- Limite global de cartas candidatas à mão da CPU.
- Limites individuais para cada adversário.
- Recompensas de Star Chips por classificação.

Exemplo:

    python3 tools/customize.py FairDuel-v1.0.0-beta.bin --config config/challenge-example.json --output FairDuel-custom.bin

A imagem oficial permanece preservada.

## Guias

- [Guardian Stars](guides/Guardian-Stars.png)
- [Passwords das cartas](guides/Passwords.png)

## Desenvolvimento

Os scripts de desenvolvimento estão disponíveis para estudo,
modificação e futuras contribuições da comunidade.

## Estado da versão beta

A modificação foi testada no DuckStation.

A campanha completa e a compatibilidade com consoles físicos
ainda precisam de validação adicional.

A eliminação completa do acesso da CPU a informações ocultas
ainda não foi demonstrada conclusivamente.

Recomendamos fazer backup dos memory cards.

A compatibilidade de save states entre versões não é garantida.

## Créditos

- Cristóvão Belmonte (Cris): idealização, desenvolvimento
  colaborativo, balanceamento e testes.
- Sol (ChatGPT): colaboração técnica, engenharia reversa,
  programação, documentação e guias ilustrados.

## Licença

As ferramentas e os códigos desenvolvidos para o Fair Duel
são disponibilizados sob a licença MIT.

O projeto não distribui imagens do jogo original,
arquivos BIOS ou executáveis proprietários.

Yu-Gi-Oh! e Forbidden Memories pertencem aos respectivos
detentores de seus direitos.

Este é um projeto de fãs, sem afiliação com a Konami.

---

**sol&cris — 2026**

De fãs, para fãs.
