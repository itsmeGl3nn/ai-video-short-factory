'use strict';
// Local-only RGB encoder input. One process per changed scene keeps the memory
// bound independent of episode length. The encoder receives no network locations.
const fs=require('node:fs');
const {once}=require('node:events');
const {createCanvas,loadImage}=require('@napi-rs/canvas');
const {stage}=require('./gym-stage.cjs');

async function draw(){
  const job=JSON.parse(fs.readFileSync(0,'utf8'));
  const bg=await loadImage(job.background);
  const canvas=createCanvas(job.width,job.height);
  const c=canvas.getContext('2d');
  c.scale(job.width/540,job.height/960);
  const paint=stage(c,bg);
  for(let i=0;i<job.motion.length;i++){
    paint(job,i);
    // Wait for completion since the canvas buffer may alias the next frame.
    if(!process.stdout.write(Buffer.from(canvas.data())))await once(process.stdout,'drain');
  }
}
draw().catch(e=>{console.error(e.stack);process.exitCode=1});

