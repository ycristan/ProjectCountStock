import { defineConfig } from 'eslint/config'
import nextVitals from 'eslint-config-next/core-web-vitals'
import nextTs from 'eslint-config-next/typescript'

export default defineConfig([
  // Skill de telas copiada do projeto original (código de terceiros, não é do app).
  { ignores: ['.claude/**'] },
  ...nextVitals,
  ...nextTs,
  // Os testes carregam o código em vm e guardam o resultado numa variável local chamada `module`.
  { files: ['tests/**'], rules: { '@next/next/no-assign-module-variable': 'off' } },
])
