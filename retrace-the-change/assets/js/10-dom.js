'use strict';
// Shared namespace for the page scripts; each later file adds to it.
const OTC = {};

OTC.h = function h(tag, attrs, ...children) {
  const node = document.createElement(tag);
  Object.entries(attrs || {}).forEach(([key, value]) => OTC.setAttr(node, key, value));
  children.flat(Infinity).forEach((child) => OTC.append(node, child));
  return node;
};

OTC.setAttr = function setAttr(node, key, value) {
  if (value == null || value === false) return;
  if (key === 'class') node.className = value;
  else if (key === 'html') node.innerHTML = value; // only ever given sanitized or escaped HTML
  else if (key.startsWith('on')) node.addEventListener(key.slice(2), value);
  else node.setAttribute(key, value === true ? '' : String(value));
};

OTC.append = function append(node, child) {
  if (child == null || child === false) return;
  node.append(child instanceof Node ? child : String(child));
};

OTC.escapeHtml = function escapeHtml(text) {
  const entities = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
  return String(text ?? '').replace(/[&<>"']/g, (char) => entities[char]);
};

OTC.plural = (count, word) => `${count} ${word}${count === 1 ? '' : 's'}`;

// localStorage can be missing or throw (private windows, blocked storage);
// progress then lasts only as long as the tab.
OTC.store = {
  get(key, fallback) {
    try { return JSON.parse(localStorage.getItem(key)) ?? fallback; } catch { return fallback; }
  },
  set(key, value) {
    try { localStorage.setItem(key, JSON.stringify(value)); } catch { /* no storage: keep going */ }
  },
};
