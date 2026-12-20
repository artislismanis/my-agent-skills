const js = require('@eslint/js');
const globals = require('globals');
const tseslint = require('typescript-eslint');

module.exports = [
  js.configs.recommended,
  ...tseslint.configs.recommended,
  { languageOptions: { globals: globals.node } },
  {
    files: [
      'plugins/diagramming/excalidraw-diagrams/skills/excalidraw-diagrams/scripts/render.mjs',
    ],
    languageOptions: { globals: { document: 'writable' } },
  },
];
