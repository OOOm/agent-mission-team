const { fileURLToPath, pathToFileURL } = require('node:url');

function paths() {
  return {
    packageRoot: fileURLToPath(new URL('./', pathToFileURL(__filename))),
    skillsDir: fileURLToPath(new URL('./skills/', pathToFileURL(__filename))),
  };
}

module.exports = { paths };
