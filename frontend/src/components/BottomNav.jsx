import Icon from "./Icon";
const items = [
  ["scan", "Scan", "/", "camera"],
  ["motifs", "Motifs", "/motifs", "motif"],
  ["about", "About", "/about", "info"],
];
export default function BottomNav({ active, navigate }) {
  return (
    <nav className="bottom-nav" aria-label="Main">
      {items.map(([id, label, path, icon]) => (
        <a
          className={"nav-item" + (active === id ? " active" : "")}
          href={path}
          aria-current={active === id ? "page" : undefined}
          key={id}
          onClick={(e) => {
            e.preventDefault();
            navigate(path);
          }}
        >
          <span className="nav-icon">
            <Icon name={icon} />
          </span>
          {label}
        </a>
      ))}
    </nav>
  );
}
