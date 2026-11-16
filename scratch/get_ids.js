const fs = require('fs');
const content = fs.readFileSync('web/app.js', 'utf8');
const lines = content.split('\n');
for (let i = 4905; i < 5600; i++) {
  if (lines[i].includes('"id":')) {
    console.log(lines[i].trim());
  }
}
