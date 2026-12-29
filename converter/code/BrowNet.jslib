mergeInto(LibraryManager.library, {
  $BROWNET: { all: {}, next: 1 },
  BrowNetOpen: function (path) {
    var o = { box: [], state: 0, w: null }, id = BROWNET.next++; BROWNET.all[id] = o;
    try {
      var w = o.w = new WebSocket((location.protocol == 'https:' ? 'wss://' : 'ws://') + location.host + Pointer_stringify(path)); w.binaryType = 'arraybuffer';
      w.onopen = function () { o.state = 1; }; w.onclose = w.onerror = function () { o.state = 2; }; w.onmessage = function (e) { o.box.push(new Uint8Array(e.data)); };
    } catch (e) { o.state = 2; }
    return id;
  },
  BrowNetState: function (id) { var o = BROWNET.all[id]; return o ? o.state : 2; },
  BrowNetSize: function (id) { var o = BROWNET.all[id]; return o && o.box.length ? o.box[0].length : -1; },
  BrowNetRead: function (id, into, length) { var m = BROWNET.all[id].box.shift(); HEAPU8.set(m.subarray(0, length), into); },
  BrowNetSend: function (id, data, length) { var o = BROWNET.all[id]; if (o && o.state == 1) o.w.send(HEAPU8.slice(data, data + length)); },
  BrowNetClose: function (id) { var o = BROWNET.all[id]; if (!o) return; delete BROWNET.all[id]; try { o.w.onmessage = o.w.onclose = o.w.onerror = null; o.w.close(); } catch (e) {} },
  BrowNetOpen__deps: ['$BROWNET'], BrowNetState__deps: ['$BROWNET'], BrowNetSize__deps: ['$BROWNET'], BrowNetRead__deps: ['$BROWNET'], BrowNetSend__deps: ['$BROWNET'], BrowNetClose__deps: ['$BROWNET']
});
