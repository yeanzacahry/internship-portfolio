'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),test=require('node:test');
const html=fs.readFileSync(require('node:path').join(__dirname,'arena-duel.html'),'utf8');
const src=html.match(/<script id="game-core">([\s\S]*?)<\/script>/)[1];
const sandbox={module:{exports:{}}};vm.runInNewContext(src,sandbox);const C=sandbox.module.exports;
function run(g,n,input={}){for(let i=0;i<n;i++)C.tick(g,input);return g}
test('presets expose distinct dodge windows and preserve default state',()=>{const a=C.create('A'),b=C.create('B');assert.equal(a.p.hp,100);assert.ok(b.cfg.dashI>a.cfg.dashI);assert.throws(()=>C.create('X'));});
test('normal movement and boundary clamps',()=>{const g=C.create();const x=g.p.x;run(g,40,{x:1});assert.ok(g.p.x>x);g.p.x=770;C.tick(g,{x:1});assert.equal(g.p.x,770)});
test('attack has windup and recovery; in range hit changes health once',()=>{const g=C.create();g.b.x=g.p.x+60;g.b.y=g.p.y;g.b.mode='recover';g.b.timer=1;C.tick(g,{attack:true});assert.equal(g.b.hp,180);run(g,11);assert.equal(g.b.hp,156);run(g,10);assert.equal(g.b.hp,156)});
test('attack out of range produces miss',()=>{const g=C.create();g.b.mode='recover';g.b.timer=1;C.tick(g,{attack:true});run(g,11);assert.ok(g.events.some(e=>e.type==='attack_miss'));assert.equal(g.b.hp,180)});
test('stamina prevents attack and regenerates',()=>{const g=C.create();g.p.stamina=0;C.tick(g,{attack:true});assert.equal(g.stats.attacks,0);run(g,60);assert.ok(g.p.stamina>15)});
test('dash consumes stamina and has finite invulnerability',()=>{const g=C.create();C.tick(g,{dash:true});assert.ok(g.p.stamina<100);assert.ok(g.p.iframe>0);run(g,30);assert.equal(g.p.iframe,0);assert.equal(g.p.mode,'free')});
test('ring attack deals damage inside radius but not outside',()=>{for(const inside of [true,false]){const g=C.create();g.b.mode='telegraph';g.b.timer=.001;g.b.target={x:g.p.x+(inside?0:140),y:g.p.y};C.tick(g);assert.equal(g.p.hp,inside?80:100)}});
test('dash iframe avoids a telegraphed hit',()=>{const g=C.create();g.b.mode='telegraph';g.b.timer=.001;g.b.target={x:g.p.x,y:g.p.y};g.p.iframe=.15;C.tick(g);assert.equal(g.p.hp,100);assert.equal(g.stats.evades,1)});
test('line hitbox checks front and perpendicular distance',()=>{const g=C.create();g.b.x=300;g.b.y=250;g.b.target={x:550,y:250};g.b.attack='line';g.p.x=450;g.p.y=250;assert.ok(C.inDanger(g));g.p.y=320;assert.ok(!C.inDanger(g));g.p.y=250;g.p.x=240;assert.ok(!C.inDanger(g))});
test('boss changes phase once and win freezes simulation',()=>{const g=C.create();g.b.x=g.p.x+60;g.b.y=g.p.y;g.b.hp=100;g.b.mode='recover';g.b.timer=9;C.tick(g,{attack:true});run(g,11);assert.equal(g.b.phase,2);assert.equal(g.events.filter(e=>e.type==='boss_phase').length,1);g.b.hp=1;run(g,18);C.tick(g,{attack:true});run(g,11);assert.equal(g.status,'won');const t=g.time;run(g,60);assert.equal(g.time,t)});
test('defeat records outcome and export is isolated',()=>{const g=C.create();g.p.hp=10;g.b.mode='telegraph';g.b.timer=.001;g.b.target={x:g.p.x,y:g.p.y};C.tick(g);assert.equal(g.status,'lost');const out=C.exportRun(g);assert.equal(out.outcome,'lost');assert.equal(out.schema,'echo-arena/v1');out.events[0].type='changed';assert.equal(g.events[0].type,'start')});
test('fixed-step guards prevent nonfinite or oversized dt',()=>{const g=C.create();assert.throws(()=>C.tick(g,{},Infinity));assert.throws(()=>C.tick(g,{},.5));assert.throws(()=>C.tick(g,{},0))});
