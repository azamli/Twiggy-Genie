export default function ToolTrace({ name, args }) {
  return <div className="trace">Genie ran {name} {JSON.stringify(args)}</div>;
}
