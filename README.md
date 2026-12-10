# secure-repo-template

Template de repositório com as verificações de segurança ligadas desde o primeiro commit: gitleaks no pre-commit e no CI, Dependabot, CodeQL e Trivy, cada scanner com prova de que detecta.

Projeto de estudo pessoal, com dados sintéticos.

## Problema

Segurança costuma entrar no repositório depois do primeiro incidente: um token commitado, uma action desatualizada, uma imagem rodando como root. E scanners mal configurados passam em silêncio, o que parece igual a "nada encontrado". Este template já nasce com as verificações e com controles positivos: o CI planta um problema falso e exige que o scanner acuse.

## Arquitetura

```mermaid
flowchart LR
    dev["Commit local"] -->|"pre-commit: gitleaks, actionlint, higiene"| push["Push ou pull request"]
    push --> ci["ci.yml: testes, pre-commit, controle do gitleaks, gitleaks no histórico"]
    push --> codeql["codeql.yml: python e actions, security-extended"]
    push --> trivy["trivy.yml: arquivos, configuração, imagem e controle positivo"]
    dep["Dependabot semanal: actions e imagem base"] -->|"pull request"| push
    codeql -->|"SARIF: upload se público, artefato se privado"| sarif["Resultados"]
```

O código de exemplo em [app/service.py](app/service.py) é um serviço HTTP mínimo, só biblioteca padrão, que existe para os scanners terem o que analisar. Troque pelo seu código ao usar o template.

## Como rodar

Requisitos: Python 3.12, gitleaks e pre-commit. Docker só para a parte do Trivy.

```bash
pipx install pre-commit
pre-commit install                    # gitleaks e demais hooks a cada commit
pre-commit run --all-files

python -m unittest discover -s tests -t .
python scripts/selftest_gitleaks.py   # token falso precisa ser acusado
gitleaks git . --config .gitleaks.toml

docker build -t secure-repo-template .
docker run --rm -p 8080:8080 secure-repo-template
curl "http://localhost:8080/saudacao?nome=Ana"
```

Para usar como template: "Use this template" no GitHub, depois ligue em Settings o relato privado de vulnerabilidades e a proteção da branch `main` exigindo os checks `ci`, `codeql` e `trivy`.

## Decisões

- **gitleaks em dois lugares.** O pre-commit pega o segredo antes de existir commit; o CI pega quem não instalou o hook e varre todo o histórico. Só o CI é garantia, o hook é conforto.
- **Controles positivos.** [scripts/selftest_gitleaks.py](scripts/selftest_gitleaks.py) gera na hora um token falso, nunca gravado no repositório, e exige que a configuração do projeto o acuse. O job do Trivy faz o mesmo com um Dockerfile ruim. Sem isso, uma regra quebrada passaria como "nenhum achado".
- **CodeQL com `security-extended` e falha por alerta.** O conjunto padrão deixa de fora consultas úteis, como injeção em log. Em repositório privado sem Advanced Security o upload de SARIF não é aceito, então a análise roda igual, o resultado vira artefato e o job falha se houver alerta. Quando o repositório for público, o upload liga sozinho.
- **CodeQL também nos workflows.** Actions são código com acesso ao token; a linguagem `actions` pega injeção de expressão e permissões excessivas.
- **Trivy em três camadas.** Arquivos (dependências, segredos), configuração (Dockerfile) e imagem construída. Na imagem, só falha o que tem correção disponível, para o CI não travar por CVE sem saída.
- **Versões fixas e atualização explícita.** Action de terceiro fixada por SHA (a consulta `actions/unpinned-tag` do CodeQL barra tag móvel), gitleaks baixado com checksum conferido, imagem do Trivy com versão fixa, Dependabot agrupando atualizações de actions numa única revisão semanal.
- **Permissões mínimas por padrão.** Todo workflow começa com `contents: read`; só o job do CodeQL pede `security-events: write`.
- **Container sem root, com healthcheck e sem instalador.** UID fixo, pacotes do sistema atualizados no build e pip removido, já que o app só usa a biblioteca padrão.

## Testes e validações

- 6 testes do exemplo (`unittest`), incluindo entrada maliciosa recusada com 400.
- `pre-commit run --all-files`: gitleaks, actionlint, YAML, JSON, chave privada, arquivos grandes e espaços.
- Controle positivo do gitleaks e varredura de todo o histórico com `gitleaks/gitleaks-action@v2`.
- CodeQL em Python e Actions, falhando com qualquer alerta.
- Trivy em arquivos, configuração e imagem, mais o controle positivo com Dockerfile ruim.
- Varredura de GUIDs e IPs que pareçam reais.

## Limitações e próximos passos

- Actions oficiais (`actions/*`, `github/*`) ainda por tag; só a de terceiro está fixada por SHA. Próximo passo: fixar todas.
- O Dependabot abre pull requests logo no primeiro push; elas precisam de revisão como qualquer mudança, inclusive saltos de versão maior.
- Proteção de branch e relato privado de vulnerabilidades dependem de configuração manual no GitHub; um script com `gh api` deixaria isso reproduzível.
- Sem SBOM nem assinatura de imagem. Próximo passo: gerar SBOM com o Trivy e assinar com cosign por OIDC.
- Os hooks do pre-commit são atualizados à mão com `pre-commit autoupdate`.

## Licença

[MIT](LICENSE)
