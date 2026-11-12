import { createContext, useContext, useEffect, useRef, useState } from "react";

/** Width of an element, updated on resize. Charts redraw from it. */
export function useWidth(min = 280) {
  const ref = useRef(null);
  const [w, setW] = useState(min);
  useEffect(() => {
    if (!ref.current) return;
    const ro = new ResizeObserver(([e]) => setW(Math.max(min, Math.floor(e.contentRect.width))));
    ro.observe(ref.current);
    return () => ro.disconnect();
  }, [min]);
  return [ref, w];
}

export const TipContext = createContext({ show() {}, hide() {} });
export const useTip = () => useContext(TipContext);
