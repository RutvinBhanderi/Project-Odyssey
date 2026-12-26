/**
 * The building blocks of the soundscape. Everything is generated in the browser,
 * so there are no recordings to download or license.
 */
export type Kit = {
  ctx: BaseAudioContext;
  /** A slow random curve between -1 and 1, for gusts and other uneven movement. */
  drift: AudioBuffer;
  /** Everything is heard through here. */
  out: AudioNode;
  /** The scenes' own sound, which dips under anything the visitor does. */
  background: GainNode;
  /** The echo of a large metal room. */
  room: AudioNode;
  /** Repeats that bounce from side to side. */
  echo: AudioNode;
};

type Filter = [type: BiquadFilterType, frequency: number, q?: number];

/** Joins the end of a buffer to its start so that it loops without a click. */
function loop(ctx: BaseAudioContext, channels: number, seconds: number, fill: (data: Float32Array) => void) {
  const length = Math.floor(ctx.sampleRate * seconds);
  const blend = Math.floor(length / 10);
  const buffer = ctx.createBuffer(channels, length, ctx.sampleRate);
  for (let channel = 0; channel < channels; channel++) {
    const raw = new Float32Array(length + blend);
    fill(raw);
    const data = buffer.getChannelData(channel);
    data.set(raw.subarray(0, length));
    for (let i = 0; i < blend; i++) {
      const t = i / blend;
      data[i] = raw[i] * Math.sqrt(t) + raw[length + i] * Math.sqrt(1 - t);
    }
  }
  return buffer;
}

function driftCurve(rate: number) {
  return (data: Float32Array) => {
    let from = 0;
    let to = Math.random() * 2 - 1;
    const step = Math.floor(rate * 1.3);
    for (let i = 0; i < data.length; i++) {
      const at = i % step;
      if (at === 0 && i > 0) {
        from = to;
        to = Math.random() * 2 - 1;
      }
      const t = at / step;
      data[i] = from + (to - from) * t * t * (3 - 2 * t);
    }
  };
}

function createEcho(ctx: BaseAudioContext, ...outs: AudioNode[]) {
  const input = ctx.createDelay(1);
  input.delayTime.value = 0.19;
  const other = ctx.createDelay(1);
  other.delayTime.value = 0.19;
  // Each repeat is quieter and duller than the last.
  const fade = ctx.createGain();
  fade.gain.value = 0.42;
  const dull = ctx.createBiquadFilter();
  dull.type = "lowpass";
  dull.frequency.value = 2400;
  input.connect(other).connect(dull).connect(fade).connect(input);
  ([[input, -0.75], [other, 0.75]] as const).forEach(([delay, pan]) => {
    const panner = ctx.createStereoPanner();
    panner.pan.value = pan;
    const volume = ctx.createGain();
    volume.gain.value = 0.5;
    delay.connect(volume).connect(panner);
    outs.forEach((out) => panner.connect(out));
  });
  return input;
}

const BACKGROUND = 0.75;

/** Lowers the background for a moment so that a small sound is heard clearly. */
export function dip({ ctx, background }: Kit, seconds: number) {
  const now = ctx.currentTime;
  background.gain.cancelScheduledValues(now);
  background.gain.setTargetAtTime(BACKGROUND * 0.4, now, 0.02);
  background.gain.setTargetAtTime(BACKGROUND, now + seconds, 0.3);
}

export function createKit(ctx: BaseAudioContext, out: AudioNode): Kit {
  const impulse = ctx.createBuffer(2, Math.floor(ctx.sampleRate * 1.8), ctx.sampleRate);
  for (let channel = 0; channel < 2; channel++) {
    const data = impulse.getChannelData(channel);
    let dull = 0;
    for (let i = 0; i < data.length; i++) {
      const t = i / data.length;
      // The tail loses its high notes first, as it does in a real room.
      dull += (Math.random() * 2 - 1 - dull) * (0.7 - 0.6 * t);
      data[i] = dull * (1 - t) ** 3;
    }
  }
  const room = ctx.createConvolver();
  room.buffer = impulse;
  room.connect(out);
  const background = ctx.createGain();
  background.gain.value = BACKGROUND;
  background.connect(out);
  return {
    ctx,
    out,
    background,
    room,
    echo: createEcho(ctx, out, room),
    drift: loop(ctx, 1, 17, driftCurve(ctx.sampleRate)),
  };
}

/** Sounds that keep running until the scene is left. */
export class Bed {
  readonly level: GainNode;
  private sources: AudioScheduledSourceNode[] = [];
  private timers = new Set<number>();

  constructor(readonly kit: Kit) {
    this.level = kit.ctx.createGain();
    this.level.gain.value = 0;
    this.level.connect(kit.background);
  }

  private chain(source: AudioNode, filters: Filter[], gain: number, pan = 0) {
    const { ctx } = this.kit;
    let node = source;
    const made = filters.map(([type, frequency, q = 0.7]) => {
      const filter = ctx.createBiquadFilter();
      filter.type = type;
      filter.frequency.value = frequency;
      filter.Q.value = q;
      node.connect(filter);
      node = filter;
      return filter;
    });
    const volume = ctx.createGain();
    volume.gain.value = gain;
    const panner = ctx.createStereoPanner();
    panner.pan.value = pan;
    node.connect(volume).connect(panner).connect(this.level);
    return { volume, filters: made };
  }

  private oscillator(type: OscillatorType, frequency: number, to: AudioNode, detune = 0) {
    const note = this.kit.ctx.createOscillator();
    note.type = type;
    note.frequency.value = frequency;
    note.detune.value = detune;
    note.connect(to);
    note.start();
    this.sources.push(note);
    return note;
  }

  /** A wide synthesiser chord. Its tone slowly opens and closes by `depth` around `open`, in hertz. */
  synth(notes: number[], gain: number, open: number, depth: number) {
    const { ctx, room } = this.kit;
    notes.forEach((frequency, i) => {
      const trio = ctx.createGain();
      // Buzzing waves sound like a motor when they are low, so the low notes are smooth.
      const wave = frequency < 210 ? "sine" : "sawtooth";
      for (const detune of [-7, 0, 6]) this.oscillator(wave, frequency, trio, detune);
      const volume = gain * (notes[0] / frequency) ** 0.4;
      const voice = this.chain(trio, [["lowpass", open, 1.5], ["lowpass", open * 2.5]], volume, (i / (notes.length - 1) - 0.5) * (i % 2 ? 1.2 : -1.2));
      this.wander(voice.filters[0].frequency, depth, 0.35 + i * 0.07);
      this.wander(voice.volume.gain, volume * 0.35, 0.3 + i * 0.05);
    });
    const send = ctx.createGain();
    send.gain.value = 0.2;
    this.level.connect(send).connect(room);
  }

  /** Lets a value wander unevenly by up to `depth`. */
  wander(target: AudioParam, depth: number, speed = 1) {
    const source = this.kit.ctx.createBufferSource();
    source.buffer = this.kit.drift;
    source.loop = true;
    source.playbackRate.value = speed;
    const amount = this.kit.ctx.createGain();
    amount.gain.value = depth;
    source.connect(amount).connect(target);
    source.start(0, Math.random() * 15);
    this.sources.push(source);
  }

  /** Repeats a small sound at uneven intervals, in seconds. */
  every(from: number, to: number, play: () => void) {
    const next = () => {
      const timer = window.setTimeout(
        () => {
          this.timers.delete(timer);
          // Browsers hold timers back in a hidden tab, and the sound is paused there.
          if (this.kit.ctx.state === "running") play();
          next();
        },
        (from + Math.random() * (to - from)) * 1000,
      );
      this.timers.add(timer);
    };
    next();
  }

  fadeIn(seconds: number) {
    this.level.gain.setTargetAtTime(1, this.kit.ctx.currentTime, seconds / 3);
  }

  /** Fades out, then frees everything. */
  leave(seconds: number) {
    this.timers.forEach((timer) => window.clearTimeout(timer));
    this.timers.clear();
    const now = this.kit.ctx.currentTime;
    this.level.gain.cancelScheduledValues(now);
    this.level.gain.setTargetAtTime(0, now, seconds / 4);
    this.sources.forEach((source) => source.stop(now + seconds * 1.5));
    const [last] = this.sources;
    if (last) last.onended = () => this.level.disconnect();
  }
}

type Shot = { from: number; to?: number; seconds: number; gain: number; delay?: number; pan?: number };

function shape({ ctx }: Kit, to: AudioNode, { seconds, gain, delay = 0, pan = 0 }: Shot, attack: number) {
  const at = ctx.currentTime + delay;
  const volume = ctx.createGain();
  volume.gain.setValueAtTime(0, at);
  volume.gain.linearRampToValueAtTime(gain, at + attack);
  volume.gain.exponentialRampToValueAtTime(0.0001, at + seconds);
  const panner = ctx.createStereoPanner();
  panner.pan.value = pan;
  volume.connect(panner).connect(to);
  return { at, end: at + seconds + 0.05, volume, panner };
}

/**
 * A digital, glassy note: one wave bends the pitch of another. `ratio` sets how
 * metallic it is and `bite` how bright it starts.
 */
export function glass(kit: Kit, to: AudioNode, shot: Shot & { ratio: number; bite: number; echo?: number }) {
  const { ctx } = kit;
  const { from, to: target = from, seconds, ratio, bite, echo = 0 } = shot;
  const { at, end, volume, panner } = shape(kit, to, shot, 0.004);
  const note = ctx.createOscillator();
  const bend = ctx.createOscillator();
  const amount = ctx.createGain();
  for (const [oscillator, scale] of [[note, 1], [bend, ratio]] as const) {
    oscillator.frequency.setValueAtTime(from * scale, at);
    oscillator.frequency.exponentialRampToValueAtTime(target * scale, at + Math.min(seconds, 0.12));
    oscillator.start(at);
    oscillator.stop(end);
  }
  amount.gain.setValueAtTime(from * bite, at);
  amount.gain.exponentialRampToValueAtTime(from * 0.05, at + seconds * 0.6);
  bend.connect(amount).connect(note.frequency);
  note.connect(volume);
  if (echo > 0) {
    const send = ctx.createGain();
    send.gain.value = echo;
    panner.connect(send).connect(kit.echo);
  }
}

/** A smooth, pure glide from one pitch to another. */
export function glide(kit: Kit, to: AudioNode, shot: Shot & { echo?: number }) {
  const { ctx } = kit;
  const { from, to: target = from, seconds, echo = 0 } = shot;
  const { at, end, volume, panner } = shape(kit, to, shot, seconds * 0.4);
  for (const detune of [-6, 6]) {
    const note = ctx.createOscillator();
    note.detune.value = detune;
    note.frequency.setValueAtTime(from, at);
    note.frequency.exponentialRampToValueAtTime(target, at + seconds * 0.8);
    note.connect(volume);
    note.start(at);
    note.stop(end);
  }
  if (echo > 0) {
    const send = ctx.createGain();
    send.gain.value = echo;
    panner.connect(send).connect(kit.echo);
  }
}
