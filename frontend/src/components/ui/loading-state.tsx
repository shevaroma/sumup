export const LoadingState = ({ label = "Loading…" }: { label?: string }) => {
  return (
    <p className="py-8 text-center text-sm text-slate-500" role="status">
      {label}
    </p>
  );
};
