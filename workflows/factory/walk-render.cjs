'use strict';
// One frame in flight. Do not mutate a Skia pixel buffer until it has drained.
const {once}=require('node:events');
const {readFileSync}=require('node:fs');
const {createCanvas,loadImage}=require('@napi-rs/canvas');
const {stage}=require('./walk-stage.cjs');

async function run(){
  const task=JSON.parse(readFileSync(0,'utf8'));
  const image=await loadImage(task.background);
  const canvas=createCanvas(task.width,task.height);
  const c=canvas.getContext('2d');
  c.scale(task.width/540,task.height/960);
  const paint=stage(c,image);
  for(let i=0;i<task.motion.length;i++){
    paint(task,i);
    if(!process.stdout.write(Buffer.from(canvas.data())))await once(process.stdout,'drain');
  }
}
run().catch(e=>{console.error(e.stack);process.exitCode=1});

