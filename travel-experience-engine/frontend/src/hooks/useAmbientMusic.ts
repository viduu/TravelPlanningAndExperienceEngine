import { useRef, useState, useCallback } from 'react';

// Pentatonic C-major scale frequencies (C4, D4, E4, G4, A4, C5)
const PENTA = [261.63, 293.66, 329.63, 392.00, 440.00, 523.25];
// Bass drones (C2, G2, C3)
const BASS  = [65.41, 98.00, 130.81];

export function useAmbientMusic() {
  const ctxRef    = useRef<AudioContext | null>(null);
  const masterRef = useRef<GainNode | null>(null);
  const nodesRef  = useRef<(OscillatorNode | GainNode)[]>([]);
  const [playing, setPlaying] = useState(false);

  const buildSoundscape = useCallback((ctx: AudioContext, master: GainNode) => {
    const nodes: (OscillatorNode | GainNode)[] = [];

    // Helper: create a reverb-like delay
    const makeDelay = (time: number, feedback: number) => {
      const delay = ctx.createDelay(2.0);
      const fb    = ctx.createGain();
      delay.delayTime.value = time;
      fb.gain.value = feedback;
      delay.connect(fb);
      fb.connect(delay);
      return delay;
    };

    const delay = makeDelay(0.45, 0.3);
    delay.connect(master);

    // --- Warm bass drones ---
    BASS.forEach((freq, i) => {
      const osc  = ctx.createOscillator();
      const gain = ctx.createGain();
      const lpf  = ctx.createBiquadFilter();

      osc.type = 'sine';
      osc.frequency.value = freq;
      gain.gain.value = 0.06;
      lpf.type = 'lowpass';
      lpf.frequency.value = 320;

      // Slow pitch LFO for living warmth
      const lfo     = ctx.createOscillator();
      const lfoGain = ctx.createGain();
      lfo.frequency.value  = 0.08 + i * 0.04;
      lfoGain.gain.value   = 1.2;
      lfo.connect(lfoGain);
      lfoGain.connect(osc.frequency);
      lfo.start();
      nodes.push(lfo);

      osc.connect(lpf);
      lpf.connect(gain);
      gain.connect(master);
      osc.start();
      nodes.push(osc, gain);
    });

    // --- Mid shimmer pads ---
    PENTA.forEach((freq, i) => {
      const osc  = ctx.createOscillator();
      const gain = ctx.createGain();
      const lpf  = ctx.createBiquadFilter();

      osc.type = 'triangle';
      osc.frequency.value = freq;
      gain.gain.value = 0.022;
      lpf.type = 'bandpass';
      lpf.frequency.value = freq * 1.5;
      lpf.Q.value = 0.7;

      // Amplitude LFO — gentle swell
      const lfo     = ctx.createOscillator();
      const lfoGain = ctx.createGain();
      lfo.frequency.value  = 0.05 + i * 0.02;
      lfoGain.gain.value   = 0.015;
      lfo.connect(lfoGain);
      lfoGain.connect(gain.gain);
      lfo.start();
      nodes.push(lfo);

      osc.connect(lpf);
      lpf.connect(gain);
      gain.connect(delay);   // send to delay for space
      gain.connect(master);
      osc.start();
      nodes.push(osc, gain);
    });

    // --- High sparkle harmonics (soft) ---
    [1046.5, 1174.66, 1318.51].forEach((freq, i) => {
      const osc  = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'sine';
      osc.frequency.value = freq;
      gain.gain.value = 0.008;

      const lfo     = ctx.createOscillator();
      const lfoGain = ctx.createGain();
      lfo.frequency.value  = 0.03 + i * 0.015;
      lfoGain.gain.value   = 0.005;
      lfo.connect(lfoGain);
      lfoGain.connect(gain.gain);
      lfo.start();
      nodes.push(lfo);

      osc.connect(gain);
      gain.connect(delay);
      osc.start();
      nodes.push(osc, gain);
    });

    nodesRef.current = nodes;
  }, []);

  const play = useCallback(() => {
    const ctx    = new AudioContext();
    const master = ctx.createGain();
    master.gain.setValueAtTime(0, ctx.currentTime);
    master.gain.linearRampToValueAtTime(0.55, ctx.currentTime + 2.5); // fade in
    master.connect(ctx.destination);

    ctxRef.current    = ctx;
    masterRef.current = master;

    buildSoundscape(ctx, master);
    setPlaying(true);
  }, [buildSoundscape]);

  const stop = useCallback(() => {
    const ctx    = ctxRef.current;
    const master = masterRef.current;
    if (!ctx || !master) return;

    // Fade out
    master.gain.setValueAtTime(master.gain.value, ctx.currentTime);
    master.gain.linearRampToValueAtTime(0, ctx.currentTime + 1.5);

    setTimeout(() => {
      nodesRef.current.forEach(n => {
        try { (n as OscillatorNode).stop?.(); } catch {}
      });
      nodesRef.current = [];
      ctx.close();
      ctxRef.current    = null;
      masterRef.current = null;
    }, 1600);

    setPlaying(false);
  }, []);

  const toggle = useCallback(() => {
    if (playing) stop(); else play();
  }, [playing, play, stop]);

  return { playing, toggle };
}
