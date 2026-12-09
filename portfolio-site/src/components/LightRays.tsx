"use client";
import { useEffect, useRef } from "react";

/**
 * Volumetric "stage light" rays rendered with a tiny OGL fragment shader.
 * The beam falls from the top centre, sways slowly and leans toward the mouse.
 */
const frag = /* glsl */ `
precision highp float;
uniform float uTime;
uniform vec2 uRes;
uniform vec2 uMouse;
uniform vec3 uColA;
uniform vec3 uColB;
varying vec2 vUv;

float hash(float n){ return fract(sin(n)*43758.5453); }
float noise(float x){ float i=floor(x); float f=fract(x); return mix(hash(i),hash(i+1.0),f*f*(3.0-2.0*f)); }

void main(){
  vec2 p = vUv * uRes;
  vec2 origin = vec2(uRes.x*0.5 + (uMouse.x-0.5)*uRes.x*0.12, uRes.y*1.08);
  vec2 d = p - origin;
  float dist = length(d);
  float ang = atan(d.x, -d.y);                 // 0 = straight down
  float lean = (uMouse.x-0.5)*0.25 + sin(uTime*0.25)*0.05;
  float a = ang - lean;
  // narrow cone with soft edge
  float cone = smoothstep(0.55, 0.0, abs(a));
  // streaks inside the cone
  float streak = 0.55 + 0.45*noise(a*28.0 + uTime*0.6) * noise(a*9.0 - uTime*0.35);
  float fall = exp(-dist / (uRes.y*0.75));
  float intensity = cone * streak * fall;
  vec3 col = mix(uColA, uColB, smoothstep(-0.4, 0.4, a));
  float alpha = clamp(intensity*1.1, 0.0, 1.0);
  gl_FragColor = vec4(col*alpha, alpha);
}`;

const vert = /* glsl */ `
attribute vec2 position;
varying vec2 vUv;
void main(){ vUv = position*0.5+0.5; gl_Position = vec4(position,0.0,1.0); }`;

export function LightRays({ className = "" }: { className?: string }) {
  const host = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const el = host.current;
    if (!el) return;
    let disposed = false;
    let cleanup = () => {};
    (async () => {
      const { Renderer, Program, Mesh, Triangle } = await import("ogl");
      if (disposed) return;
      const renderer = new Renderer({ alpha: true, premultipliedAlpha: true, dpr: Math.min(window.devicePixelRatio, 1.5) });
      const gl = renderer.gl;
      gl.canvas.style.width = "100%"; gl.canvas.style.height = "100%";
      el.appendChild(gl.canvas);
      const mouse = { x: 0.5, y: 0.5, tx: 0.5, ty: 0.5 };
      const program = new Program(gl, {
        vertex: vert, fragment: frag, transparent: true,
        uniforms: {
          uTime: { value: 0 }, uRes: { value: [1, 1] }, uMouse: { value: [0.5, 0.5] },
          uColA: { value: [0.25, 0.95, 0.8] }, uColB: { value: [0.45, 0.45, 1.0] },
        },
      });
      const mesh = new Mesh(gl, { geometry: new Triangle(gl), program });
      const resize = () => {
        const w = el.clientWidth || 1, h = el.clientHeight || 1;
        renderer.setSize(w, h);
        program.uniforms.uRes.value = [w * renderer.dpr, h * renderer.dpr];
      };
      const onMove = (e: MouseEvent) => { mouse.tx = e.clientX / window.innerWidth; mouse.ty = e.clientY / window.innerHeight; };
      resize();
      const ro = new ResizeObserver(resize); ro.observe(el);
      window.addEventListener("mousemove", onMove);
      const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      let visible = true;
      const io = new IntersectionObserver(([e]) => { visible = e.isIntersecting; }); io.observe(el);
      let raf = 0;
      const loop = (t: number) => {
        raf = requestAnimationFrame(loop);
        if (!visible) return;
        mouse.x += (mouse.tx - mouse.x) * 0.05; mouse.y += (mouse.ty - mouse.y) * 0.05;
        program.uniforms.uTime.value = reduce ? 0 : t * 0.001;
        program.uniforms.uMouse.value = [mouse.x, mouse.y];
        renderer.render({ scene: mesh });
      };
      raf = requestAnimationFrame(loop);
      cleanup = () => {
        cancelAnimationFrame(raf); ro.disconnect(); io.disconnect();
        window.removeEventListener("mousemove", onMove);
        gl.getExtension("WEBGL_lose_context")?.loseContext();
        gl.canvas.remove();
      };
    })();
    return () => { disposed = true; cleanup(); };
  }, []);

  return <div ref={host} className={`pointer-events-none absolute inset-x-0 top-0 h-[85vh] ${className}`} aria-hidden />;
}
