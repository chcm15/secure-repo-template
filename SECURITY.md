# Política de segurança

## Como relatar uma vulnerabilidade

Use o relato privado de vulnerabilidades do GitHub (aba Security, "Report a vulnerability"). Não abra issue pública com detalhes de exploração.

Inclua: versão ou commit afetado, passos para reproduzir e impacto esperado.

## O que este repositório verifica sozinho

- Segredos: gitleaks no pre-commit e no CI, em todo o histórico.
- Dependências: Dependabot para actions e imagem base.
- Código: CodeQL com o conjunto `security-extended`.
- Imagem, arquivos e configuração: Trivy (vulnerabilidades, segredos e más configurações).

## Se um segredo vazar

Revogue primeiro, limpe o histórico depois. Remover o arquivo não basta: o valor continua nos commits antigos e em clones.
