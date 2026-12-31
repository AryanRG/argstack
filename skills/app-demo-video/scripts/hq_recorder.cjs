// usage: const { startRecorder } = require('./hq_recorder.cjs'); const rec = await startRecorder(context, page, 'take.mp4'); ...; await rec.stop();
// Launch Chromium with --force-device-scale-factor=<n> and viewport: null so the frames are native pixels (see references/production.md).
// High quality take recorder: Chromium's own screencast frames (JPEG, native pixels) are fed to ffmpeg at a steady 30 fps
// by wall clock, so the file's timeline is real time. Playwright's built-in recordVideo is capped near 1 Mbit/s, too low for 4K.
const { spawn } = require('child_process');
async function startRecorder(ctx, page, out, { quality = 93 } = {}) {
  const ff = spawn('ffmpeg', ['-nostdin', '-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-',
    '-vf', 'scale=trunc(iw/2)*2:trunc(ih/2)*2', '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '9', '-pix_fmt', 'yuv420p', '-r', '30', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const cdp = await ctx.newCDPSession(page); let latest = null, t0 = null, written = 0, seen = 0, timer = null, maxQueue = 0;
  const pump = () => { if (!latest) return; const due = Math.floor((Date.now() - t0) * 30 / 1000) + 1; while (written < due) { ff.stdin.write(latest); written++; } maxQueue = Math.max(maxQueue, ff.stdin.writableLength); };
  cdp.on('Page.screencastFrame', ({ data, sessionId }) => { latest = Buffer.from(data, 'base64'); seen++; if (t0 === null) { t0 = Date.now(); timer = setInterval(pump, 16); } pump(); cdp.send('Page.screencastFrameAck', { sessionId }).catch(() => {}); });
  await cdp.send('Page.startScreencast', { format: 'jpeg', quality, everyNthFrame: 1 });
  return {
    started: () => t0,
    async stop() {
      pump(); clearInterval(timer); await cdp.send('Page.stopScreencast').catch(() => {});
      const done = new Promise(r => ff.on('close', r)); ff.stdin.end(); await done;
      return { screenFrames: seen, videoFrames: written, seconds: +(written / 30).toFixed(2), wallSeconds: +((Date.now() - t0) / 1000).toFixed(2), maxQueueMB: +(maxQueue / 1e6).toFixed(1) };
    },
  };
}
module.exports = { startRecorder };
