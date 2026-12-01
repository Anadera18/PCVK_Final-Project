import Icon from "./Icon";
export default function AppHeader({ title, onBack, dark = false }) {
  return (
    <header className={"app-header" + (dark ? " app-header-dark" : "")}>
      <button
        className="icon-button"
        type="button"
        onClick={onBack}
        aria-label="Back to scan"
      >
        <Icon name="back" />
      </button>
      <span>{title}</span>
      <i aria-hidden="true" />
    </header>
  );
}
