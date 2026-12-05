// Example shot list for reels/record.js: a 12-second vertical reel of a live page.
//   node reels/record.js reels/example-shots.js out/reel-frames
//   ffmpeg -framerate 30 -i out/reel-frames/f%04d.jpg -c:v libx264 -pix_fmt yuv420p -crf 18 -movflags +faststart reel.mp4
//
// Fields: url (the page to record), seconds (length), warm (seconds to let the page settle first),
// plan(t) -> {y: scroll position in px, hook: 0..1 opacity of the opening line, end: 0..1 opacity of the end card},
// events: [[seconds, async page => {...}]] (taps, clicks), setup: runs once after the page loads.
const { track, fade, tap, overlays } = require('./common');

// scroll keyframes: [seconds, scroll position in px]; motion between them is eased
const y = track([[0, 0], [2.5, 0], [5, 900], [6.5, 900], [9, 1800], [30, 1800]]);

module.exports = {
  url: 'http://localhost:8080/',
  seconds: 12,
  warm: 1,
  plan: t => ({ y: y(t), hook: fade(t, -1, 0, 2.2, 2.8), end: fade(t, 9.6, 10.3, 99, 100) }),
  events: [[6, tap('a, button')]],
  setup: overlays({
    hook: 'One line about the project, <em>with the key words in colour.</em>',
    end: { title: 'Project name', text: 'What it does, in one sentence.', handle: 'github.com/stanish28/soccer-aid-sjsu' },
  }),
};
