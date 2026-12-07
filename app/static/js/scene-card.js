/*
 * revrook scene card (docs/design-system.md, Scenes): the card of a node chosen in
 * a scene, shared by the Home street (scenes.js) and the companies ring of the
 * Evidence Explorer (evidence-explorer.js). The card is a non-modal popover the
 * server drew into a <template> on the page; this module clones it, never builds
 * it from strings. It stands beside its node inside the stage, or, on a narrow
 * stage (a phone), under the stage, full width, so it never covers the scene it
 * describes. Imported with the version of the importing script, like office.js.
 */

// Below this stage width the card docks under the scene instead of standing
// beside its node.
const DOCK_WIDTH = 600;
// A card that must keep clear of a name (the companies ring of the Evidence
// Explorer) also docks under a stage lower than this, where the room over or under
// a name in the middle of the stage would cut the card below (DOCK_HEIGHT - 40) / 2
// = 220 px; a tablet's 16 by 9 stage is about 360 px high. Home keeps its own rule.
const DOCK_HEIGHT = 480;

// Whether the card docks under a stage of this size: always on a narrow stage (a
// phone), and on a low one too when it must keep clear of a name.
export function docksUnder(width, height, keepsClear) {
  return width < DOCK_WIDTH || (keepsClear && height < DOCK_HEIGHT);
}

// The box of an element as drawn, rounded up to whole pixels (offsetWidth and
// offsetHeight round to the nearest pixel, up to half a pixel short of it).
function drawnSize(element) {
  const box = element.getBoundingClientRect();
  return { width: Math.ceil(box.width), height: Math.ceil(box.height) };
}

function clamp(value, low, high) {
  return Math.min(high, Math.max(low, value));
}

// Where the card stands so it keeps `air` pixels from a name it must not cover
// (REV-398: the companies ring of the Evidence Explorer draws the chosen client's
// name over its office, where the card used to open). `card` is where the card
// would stand ({ left, top, width, height }), `name` the box of the name as drawn,
// `width` and `height` the stage. The card stays where it is when it already
// keeps clear; else it moves beside the name, to the right or the left, at its own
// height, when it fits there inside the stage (8 px from its edges); else it
// stands under or over the name, on the side with more room, made no taller than
// that room (its content scrolls inside it). Returns { left, top, maxHeight },
// maxHeight null when the card keeps its own.
export function clearOfName(card, name, width, height, air = 2) {
  const right = Math.ceil(name.left + name.width);
  const bottom = Math.ceil(name.top + name.height);
  const nameLeft = Math.floor(name.left);
  const nameTop = Math.floor(name.top);
  const meets = (box) =>
    box.left < right + air && nameLeft < box.left + box.width + air && box.top < bottom + air && nameTop < box.top + box.height + air;
  if (!meets(card)) {
    return { left: card.left, top: card.top, maxHeight: null };
  }
  const top = clamp(card.top, 8, Math.max(8, height - card.height - 8));
  const beside = [right + air, nameLeft - air - card.width].filter((left) => left >= 8 && left + card.width <= width - 8);
  if (beside.length) {
    // The side nearer to where the card would have stood.
    const left = beside.reduce((a, b) => (Math.abs(a - card.left) <= Math.abs(b - card.left) ? a : b));
    return { left, top, maxHeight: null };
  }
  const left = clamp(card.left, 8, Math.max(8, width - card.width - 8));
  const under = height - 8 - (bottom + air);
  const over = nameTop - air - 8;
  if (under >= over) {
    return { left, top: bottom + air, maxHeight: Math.max(0, under) };
  }
  const high = Math.min(card.height, Math.max(0, over));
  return { left, top: nameTop - air - high, maxHeight: Math.max(0, over) };
}

// One card at a time for one stage. `onKey` gets the keys pressed in the card
// (Escape anywhere in it; every key on its heading, where the keyboard lands, so
// the keys of the scene keep choosing); `onClose(refocus)` is asked to close it:
// by its Close button (refocus, the canvas gets the focus back) or by a press
// outside it (no refocus), unless the press is in `keep` (the buttons under a
// stage that change the view, not the choice). Every listener ends with `signal`.
// `ceiling(camera, from, to)`, when given, is the highest the card may stand over
// the columns from `from` to `to`, in pixels from the top of the stage (Home's
// street: the far edge of its ground, above which the stage shows only the band).
// `avoid()`, when given, returns the box of a name the card must not cover (the
// chosen client's name on the Explorer's ring) or null (clearOfName).
export function sceneCard({ page, stage, canvas, signal, keep = null, ceiling = null, avoid = null, onKey, onClose }) {
  let card = null;

  function close() {
    if (card) {
      card.element.remove();
      card = null;
    }
  }

  // Beside `anchor` (a point of the scene) on the side with room, inside the
  // stage; docked under a narrow stage.
  function place(camera) {
    if (!card) {
      return;
    }
    const width = stage.clientWidth;
    const height = stage.clientHeight;
    const docked = docksUnder(width, height, avoid !== null);
    card.element.classList.toggle("is-docked", docked);
    if (docked) {
      card.element.style.left = "";
      card.element.style.top = "";
      card.element.style.maxHeight = "";
      if (card.element.parentNode !== stage.parentNode) {
        stage.after(card.element);
      }
      return;
    }
    if (card.element.parentNode !== stage) {
      stage.appendChild(card.element);
    }
    const point = card.anchor.clone().project(camera);
    const x = ((point.x + 1) / 2) * width;
    const y = ((1 - point.y) / 2) * height;
    // A card that keeps clear of a name is measured as drawn, so the room it keeps
    // is not half a pixel short (Home keeps its own measure).
    const wide = avoid ? drawnSize(card.element).width : card.element.offsetWidth;
    const gap = 16;
    const left = clamp(x + gap + wide > width - 8 ? x - gap - wide : x + gap, 8, Math.max(8, width - wide - 8));
    card.element.style.left = left + "px";
    // Under the ceiling; content that does not fit scrolls inside the card.
    const top = ceiling ? clamp(ceiling(camera, left, left + wide) + 8, 8, height / 2) : 8;
    card.element.style.maxHeight = height - top - 8 + "px";
    const high = avoid ? drawnSize(card.element).height : card.element.offsetHeight;
    const at = clamp(y - high / 2, top, Math.max(top, height - high - 8));
    card.element.style.top = at + "px";
    const name = avoid ? avoid() : null;
    if (name) {
      const clear = clearOfName({ left, top: at, width: wide, height: high }, name, width, height);
      card.element.style.left = clear.left + "px";
      card.element.style.top = clear.top + "px";
      if (clear.maxHeight !== null) {
        card.element.style.maxHeight = clear.maxHeight + "px";
      }
    }
  }

  // The card of the template `id` beside `anchor`; a node without a template has
  // no card. Opened from the keyboard, its heading takes the focus.
  function open(id, anchor, camera, keyed) {
    close();
    const template = id ? page.getElementById(id) : null;
    const source = template && template.content ? template.content.firstElementChild : null;
    if (!source) {
      return;
    }
    const element = source.cloneNode(true);
    const heading = element.querySelector(".rv-scene-card-title");
    const button = element.querySelector(".rv-scene-card-close");
    if (button) {
      button.addEventListener("click", () => onClose(true), { signal });
    }
    element.addEventListener(
      "keydown",
      (event) => {
        if (event.key === "Escape" || event.target === heading) {
          onKey(event);
        }
      },
      { signal }
    );
    stage.appendChild(element);
    card = { element, anchor };
    place(camera);
    if (keyed && heading) {
      heading.focus();
    }
  }

  // A press outside the card closes it; a press on the canvas picks instead
  // (another node moves the card, the ground closes it), and a press in a dialog
  // the card opened (the control drawer) leaves it, so focus can come back to it.
  page.addEventListener(
    "pointerdown",
    (event) => {
      const target = event.target;
      if (!card || target === canvas || card.element.contains(target) || (keep && keep.contains(target))) {
        return;
      }
      if (target.closest && target.closest("dialog[open]")) {
        return;
      }
      onClose(false);
    },
    { signal }
  );

  return { open, close, place };
}
