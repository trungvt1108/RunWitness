// Loaded before Octokit. Enforce the socket destination even on redirects.
const { Socket } = require('node:net');
const { origin, hostname, port } = new URL(process.env.GITHUB_BASE_URL);
if (hostname !== '127.0.0.1' || !port || origin !== 'http://127.0.0.1:' + port) {
  throw Error('Expected an IPv4 loopback origin');
}
const connect = Socket.prototype.connect;
Socket.prototype.connect = function (...args) {
  const options = Array.isArray(args[0]) ? args[0][0] : args[0];
  if (options?.host !== hostname || String(options.port) !== port || options.path) {
    process.exit(78);
  }
  return connect.apply(this, args);
};
