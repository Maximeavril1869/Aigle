/* Fabrique une partie avancée pour les essais d'affichage : node tests/partie.js [années] [graine] [âge max] */
const { joue, R } = require('./robot.js'); const a = +process.argv[2] || 13; joue(a, { graine: +process.argv[3] || 74, type: 'golfe', dif: 1, id: 'essai', nom: 'Essai' }); process.stdout.write(R.sauve());
