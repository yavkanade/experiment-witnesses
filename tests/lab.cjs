const assert = require("node:assert/strict")
const fs = require("node:fs")
const path = require("node:path")
const root = path.join(__dirname, "..")
const html = fs.readFileSync(path.join(root, "docs", "index.html"), "utf8")
const matrices = JSON.parse(fs.readFileSync(path.join(root, "examples", "pairwise.json"), "utf8"))
const model = html.match(/<script id="model">([\s\S]*?)<\/script>/)[1]
const {channels,evaluateGame,fraction} = Function(model + "\nreturn {channels,evaluateGame,fraction}")()
for (const key of ["P","Q"]) {
  assert.deepEqual(channels[key], matrices[key].map(row => row.map(x => 2*x)))
  for (const pool of [[0,1,2],[0,1],[0,2],[1,2]]) {
    for (const task of ["guess","exclude"]) {
      for (let pass = 0; pass <= 100; pass++) {
        const {cells,num,den} = evaluateGame(key,pool,task,pass)
        const n = pool.length
        const guessP = n*100 + Math.max(100,n*pass)
        const guessQ = n === 2 ? guessP : 3*Math.max(100,2*pass)
        const exclude = n === 2 ? 300 : key === "P" ? 500 : 600
        assert.equal(num, task === "exclude" ? exclude : key === "P" ? guessP : guessQ)
        assert.equal(den, 2*n)
        assert.equal(cells.reduce((a,c) => a+c.possible.length,0),den)
        for (const c of cells) {
          const possible = pool.filter(i => matrices[key][i][c.signal] > 0)
          assert.deepEqual(c.possible,possible)
          const actions = task === "guess" ? [...pool,3] : pool
          const scores = actions.map(a => a === 3 ? pass*possible.length : 100*(task === "guess" ? +possible.includes(a) : possible.length-Number(possible.includes(a))))
          const best = Math.max(...scores)
          assert.equal(c.best,best)
          assert.deepEqual(c.actions,possible.length ? actions.filter((_,i) => scores[i] === best) : [])
        }
      }
    }
  }
}
assert.equal(fraction(500,600),"5/6")
assert.equal(fraction(0,6),"0")
assert.equal(fraction(600,600),"1")
console.log("All 1,616 configurations agree with the closed forms and the published matrices.")
