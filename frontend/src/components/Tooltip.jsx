import { useLayoutEffect, useRef, useState } from "react";

export default function Tooltip({ tip }) {
  const ref = useRef(null);
  const [pos, setPos] = useState({ left: 0, top: 0 });
  useLayoutEffect(() => {
    if (!tip || !ref.current) return;
    const { offsetWidth: w, offsetHeight: h } = ref.current;
    let left = tip.x + 14, top = tip.y - h - 10;
    if (left + w > innerWidth - 8) left = tip.x - w - 14;
    if (top < 8) top = tip.y + 14;
    setPos({ left, top });
  }, [tip]);
  if (!tip) return null;
  return (
    <div className="tip" ref={ref} style={pos} role="status">
      <b>{tip.title}</b>
      {tip.lines.map((l, i) => <div key={i}>{l}</div>)}
    </div>
  );
}
