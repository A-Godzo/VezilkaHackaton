import { useState } from "react";
import { PageHeader } from "../components/ui/PageHeader";
import { ErrorNote } from "../components/ui/Feedback";
import { ConfirmDialog } from "../components/ui/ConfirmDialog";
import { useAuth } from "../contexts/AuthContext";
import { signOut } from "../services/auth";
import { deleteAccount } from "../services/dashboard";

export default function SettingsPage() {
  const { user } = useAuth();
  const [open, setOpen] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  async function remove() {
    setBusy(true);
    try { await deleteAccount(); await signOut(); } catch (e) { setError((e as Error).message); setOpen(false); }
    setBusy(false);
  }
  return (
    <>
      <PageHeader title="Settings" />
      <div className="card p-6">
        <p className="text-sm text-ink-soft">Signed in as</p>
        <p className="font-medium">{user?.email}</p>
        <button className="btn-secondary mt-5" onClick={() => signOut()}>Sign out</button>
      </div>
      <div className="card mt-6 p-6">
        <h2 className="text-xl font-medium">Delete account</h2>
        <p className="mt-1 text-sm text-ink-soft">Permanently removes your account, presentations, quizzes, attempts and chats.</p>
        {error && <div className="mt-3"><ErrorNote message={error} /></div>}
        <button className="btn mt-4 bg-red-700 text-white hover:bg-red-800" onClick={() => setOpen(true)}>Delete my account</button>
      </div>
      <ConfirmDialog open={open} title="Delete your account?" confirmLabel="Delete everything" danger busy={busy} onConfirm={remove} onCancel={() => setOpen(false)}>
        All of your data will be erased. This can't be undone.
      </ConfirmDialog>
    </>
  );
}
