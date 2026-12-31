const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const source = readFileSync(path.join(__dirname, '../static/js/menus.js'), 'utf8');

function dropdown() {
    let focused = null;
    let nested = false;
    const events = {};
    const classes = new Set();
    const menuAttrs = {};
    const links = Array.from({ length: 3 }, () => ({
        focus() { focused = this; },
        setAttribute() {},
    }));
    const items = links.map(link => ({
        nodeType: 1,
        querySelector() { return link; },
        setAttribute() {},
    }));
    items.forEach((item, index) => {
        item.previousSibling = items[index - 1];
        item.nextSibling = items[index + 1];
        links[index].parentNode = item;
    });
    const toggle = {
        addEventListener(event, callback) { events[event] = callback; },
        getAttribute() { return 'dropdown'; },
        setAttribute() {},
        focus() { focused = this; },
        blur() { focused = null; },
    };
    const menu = {
        setAttribute(key, value) { menuAttrs[key] = value; },
        contains(target) { return links.includes(target); },
        querySelectorAll(selector) { return selector === 'li' ? items : links; },
        querySelector(selector) {
            if (selector === '.pure-menu-active') return nested ? {} : null;
            if (selector === ':focus') return links.includes(focused) ? focused : null;
            if (selector.includes(':last-child')) return links[2];
            return links[0];
        },
    };
    const parent = {
        classList: { add(name) { classes.add(name); }, remove(name) { classes.delete(name); } },
        querySelector(selector) { return selector === '.pure-menu-link' ? toggle : menu; },
    };
    const document = {
        querySelectorAll() { return [parent]; },
        addEventListener(event, callback) { events[event] = callback; },
    };
    vm.runInNewContext(source, { document });
    function event(key) {
        return {
            key,
            get keyCode() { throw new Error('Deprecated keyCode was accessed'); },
            prevented: false,
            stopPropagation() {},
            preventDefault() { this.prevented = true; },
        };
    }
    return {
        links, toggle, menuAttrs,
        get focused() { return focused; },
        get open() { return classes.has('pure-menu-active'); },
        click() { events.click(event()); },
        key(key) { const e = event(key); events.keydown(e); return e; },
        setNested(value) { nested = value; },
    };
}

test('arrow keys move focus between menu items', () => {
    const menu = dropdown();
    menu.click();
    assert.equal(menu.key('ArrowDown').prevented, true);
    assert.equal(menu.focused, menu.links[0]);
    menu.key('ArrowDown');
    assert.equal(menu.focused, menu.links[1]);
    menu.key('ArrowUp');
    assert.equal(menu.focused, menu.links[0]);
});

test('up arrow starts at the last item and Escape restores the toggle focus', () => {
    const menu = dropdown();
    menu.click();
    menu.key('ArrowUp');
    assert.equal(menu.focused, menu.links[2]);
    assert.equal(menu.key('Escape').prevented, true);
    assert.equal(menu.open, false);
    assert.equal(menu.menuAttrs['aria-hidden'], true);
    assert.equal(menu.focused, menu.toggle);
});

test('closed menus, nested menus and unrelated keys retain their existing behavior', () => {
    const menu = dropdown();
    assert.equal(menu.key('ArrowDown').prevented, false);
    assert.equal(menu.focused, null);
    menu.click();
    assert.equal(menu.key('Enter').prevented, false);
    menu.setNested(true);
    assert.equal(menu.key('ArrowDown').prevented, false);
    assert.equal(menu.key('Escape').prevented, false);
    assert.equal(menu.open, true);
});
