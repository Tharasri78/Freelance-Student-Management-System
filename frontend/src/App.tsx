import { useEffect, useState, useCallback } from "react";
import {
  Award,
  BarChart3,
  BriefcaseBusiness,
  ChevronRight,
  DatabaseBackup,
  LayoutDashboard,
  Receipt,
  Search,
  Settings,
  Users,
  WalletCards,
  X,
} from "lucide-react";
import {
  createBridge,
  type HostBridge,
  type Payment,
  type Placement,
  type SaveStudentResult,
  type Student,
  type StoredFile,
  type ReceiptRecord,
} from "./bridge";
import Directory from "./Directory";

const DOC_TYPES = [
  "Aadhaar",
  "Biodata",
  "Educational Certificate",
  "ID Proof",
  "Experience Certificate",
  "CNC Certificate",
  "Company Agreement 1",
  "Company Agreement 2",
  "Company Agreement 3",
  "Other Documents",
];
const PROFILE_TABS = [
  "Student Details",
  "Fees",
  "Hostel",
  "Documents",
  "Training & Certificate",
  "Course Review",
  "Interview & Placement",
];
const NAV = [
  ["Dashboard", LayoutDashboard],
  ["Students", Users],
  ["Fees & Collections", WalletCards],
  ["Receipts", Receipt],
  ["Placement", BriefcaseBusiness],
  ["Certificates", Award],
  ["Reports & Analytics", BarChart3],
  ["Settings", Settings],
  ["Backup & Restore", DatabaseBackup],
] as const;
const COURSE_PREFERRED_OPTIONS = [
  "Normal Course",
  "Advanced Course",
  "CNC Machinist",
  "Mastercam Mill",
  "Mastercam Lathe & Mill",
  "CNC Lathe",
  "CNC Machining Centre",
  "Both",
];
const money = (v = 0) =>
  `₹ ${Math.max(0, Number(v || 0)).toLocaleString("en-IN", { minimumFractionDigits: 2 })}`;
const dateNow = () => new Date().toISOString().slice(0, 10);

function useLoad<T>(
  load: () => Promise<T>,
  deps: unknown[],
  set: (value: T) => void,
) {
  useEffect(() => {
    let active = true;
    load().then((value) => {
      if (active) set(value);
    });
    return () => {
      active = false;
    };
  }, deps);
}
function Button({
  children,
  onClick,
  primary = false,
  danger = false,
}: {
  children: React.ReactNode;
  onClick?: () => void;
  primary?: boolean;
  danger?: boolean;
}) {
  return (
    <button
      onClick={onClick}
      className={`whitespace-nowrap rounded-xl px-4 py-2.5 text-sm font-bold transition ${primary ? "bg-blue text-white hover:bg-[#265fa5]" : danger ? "bg-red-50 text-red-700 hover:bg-red-600 hover:text-white" : "border border-line bg-white text-slate-600 hover:border-blue hover:text-blue"}`}
    >
      {children}
    </button>
  );
}
function Field({
  label,
  value,
  onChange,
  type = "text",
  options,
  inputMode,
  maxLength,
  pattern,
}: {
  label: string;
  value?: string | number;
  onChange?: (v: string) => void;
  type?: string;
  options?: string[];
  inputMode?: React.HTMLAttributes<HTMLInputElement>["inputMode"];
  maxLength?: number;
  pattern?: string;
}) {
  return (
    <label className="block">
      <span className="mb-1.5 block text-xs font-bold uppercase tracking-wider text-slate-500">
        {label}
      </span>
      {options ? (
        <select
          value={String(value ?? "")}
          onChange={(e) => onChange?.(e.target.value)}
          className="h-10 w-full rounded-lg border border-line bg-white px-3 text-sm outline-none focus:border-blue"
        >
          {options.map((item) => (
            <option key={item}>{item}</option>
          ))}
        </select>
      ) : (
        <input
          type={type}
          value={value ?? ""}
          inputMode={inputMode}
          maxLength={maxLength}
          pattern={pattern}
          onChange={(e) => onChange?.(e.target.value)}
          className="h-10 w-full rounded-lg border border-line bg-white px-3 text-sm outline-none focus:border-blue"
        />
      )}
    </label>
  );
}
function Card({
  children,
  className = "",
}: {
  children: React.ReactNode;
  className?: string;
}) {
  return (
    <div
      className={`rounded-2xl border border-line bg-white shadow-soft ${className}`}
    >
      {children}
    </div>
  );
}
function PageHeader({
  label,
  title,
  description,
  action,
}: {
  label: string;
  title: string;
  description?: string;
  action?: React.ReactNode;
}) {
  return (
    <div className="flex items-end justify-between">
      <div>
        <p className="text-xs font-bold uppercase tracking-[.18em] text-blue">
          {label}
        </p>
        <h1 className="mt-2 text-3xl font-bold tracking-tight text-navy">
          {title}
        </h1>
        {description && (
          <p className="mt-2 text-sm text-slate-500">{description}</p>
        )}
      </div>
      {action}
    </div>
  );
}
function Metric({
  label,
  value,
  color = "text-navy",
}: {
  label: string;
  value: string;
  color?: string;
}) {
  return (
    <div className="rounded-2xl border border-line bg-white px-5 py-4 shadow-soft">
      <div className="text-xs font-bold uppercase tracking-wider text-slate-400">
        {label}
      </div>
      <div className={`mt-2 text-xl font-bold ${color}`}>{value}</div>
    </div>
  );
}

// SidebarLogo — displays the official logo.png inside the navy sidebar.
// Uses bridge.getLogoPath() to get the absolute file:// URL so it works in
// both dev mode and the compiled PyInstaller EXE (_internal/assets/logo.png).
function SidebarLogo({ bridge }: { bridge: HostBridge | null }) {
  const [logoUrl, setLogoUrl] = useState("");

  useEffect(() => {
    if (!bridge) return;
    bridge.getLogoPath().then((url) => {
      if (url) setLogoUrl(url);
    });
  }, [bridge]);

  if (logoUrl) {
    return (
      // Logo has navy background (#1A365D) = sidebar bg-navy → seamless blend
      <div
        style={{
          width: "100%",
          backgroundColor: "#1A365D",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          padding: "12px 8px 8px 8px",
        }}
      >
        <img
          src={logoUrl}
          alt="New Premier CNC Training Centre"
          style={{
            width: "188px",       // sidebar is 232px; leave side margins
            height: "auto",       // preserve exact 706×656 aspect ratio
            display: "block",
            objectFit: "contain",
          }}
        />
      </div>
    );
  }

  // Fallback: text header while logo loads or if bridge unavailable
  return (
    <div className="border-b border-white/10 px-7 py-7">
      <div className="text-[11px] font-semibold uppercase tracking-[.22em] text-blue-200">
        New Premier CNC
      </div>
      <div className="mt-2 text-xl font-bold">Student management</div>
    </div>
  );
}

export default function App() {
  const [bridge, setBridge] = useState<HostBridge | null>(null);
  const [screen, setScreen] = useState("Dashboard");
  const [students, setStudents] = useState<Student[]>([]);
  const [query, setQuery] = useState("");
  const [profile, setProfile] = useState<string | null>(null);
  const [newProfile, setNewProfile] = useState(false);

  useLoad(createBridge, [], setBridge);

  const refreshStudents = () => {
    if (bridge) {
      bridge.listStudents(query).then(setStudents);
    }
  };

  useLoad(
    () => (bridge ? bridge.listStudents(query) : Promise.resolve([])),
    [bridge, query],
    setStudents,
  );

  useEffect(() => {
    const handler = (event: Event) => {
      const id = (event as CustomEvent<string>).detail;
      if (id) {
        setProfile(id);
        setNewProfile(false);
      }
    };
    window.addEventListener("open-student", handler);
    const navigation = (event: Event) =>
      setScreen((event as CustomEvent<string>).detail);
    window.addEventListener("navigate-screen", navigation);
    return () => {
      window.removeEventListener("open-student", handler);
      window.removeEventListener("navigate-screen", navigation);
    };
  }, []);

  if (!bridge)
    return (
      <div className="min-h-screen bg-mist p-10 text-sm text-slate-500">
        Connecting to StudentData...
      </div>
    );

  const openNew = () => {
    setNewProfile(true);
    setProfile(null);
  };
  const openExisting = (id: string) => {
    setProfile(id);
    setNewProfile(false);
  };

  const content =
    screen === "Dashboard" ? (
      <Dashboard bridge={bridge} students={students} openStudent={openExisting} />
    ) : screen === "Students" ? (
      <Directory
        bridge={bridge}
        students={students}
        query={query}
        setQuery={setQuery}
        open={openExisting}
        newStudent={openNew}
        refresh={refreshStudents}
      />
    ) : screen === "Fees & Collections" ? (
      <Fees bridge={bridge} students={students} refreshStudents={refreshStudents} />
    ) : screen === "Receipts" ? (
      <ReceiptsView bridge={bridge} />
    ) : screen === "Placement" ? (
      <Placement bridge={bridge} />
    ) : screen === "Certificates" ? (
      <Certificates bridge={bridge} students={students} refreshStudents={refreshStudents} />
    ) : screen === "Reports & Analytics" ? (
      <Reports bridge={bridge} />
    ) : screen === "Settings" ? (
      <SettingsPage bridge={bridge} />
    ) : (
      <Backups bridge={bridge} />
    );

  return (
    <div className="flex min-h-screen bg-mist">
      <aside className="flex w-[232px] shrink-0 flex-col bg-navy text-white">
        <SidebarLogo bridge={bridge} />
        <div className="border-b border-white/10" />
        <nav className="space-y-1 px-3 py-5">
          {NAV.map(([name, Icon]) => (
            <button
              key={name}
              onClick={() => {
                setScreen(name);
                refreshStudents();
              }}
              className={`flex w-full items-center gap-3 rounded-xl px-4 py-3 text-left text-sm font-semibold ${screen === name ? "bg-white text-navy shadow-soft" : "text-blue-100 hover:bg-white/10"}`}
            >
              <Icon size={18} />
              <span>{name}</span>
              {screen === name && (
                <ChevronRight className="ml-auto" size={16} />
              )}
            </button>
          ))}
        </nav>
        <div className="mt-auto border-t border-white/10 px-6 py-5 text-xs leading-5 text-blue-100">
          Offline desktop application
          <br />
          Training since 2005
        </div>
      </aside>
      <main className="min-w-0 flex-1">
        <header className="border-b border-line bg-white px-9 py-5">
          <div className="text-sm font-semibold text-blue">
            NEW PREMIER CNC TRAINING CENTRE
          </div>
          <div className="mt-1 text-xs text-slate-500">
            19-A, Rathina Sabapathy Street, Saibaba Colony, Coimbatore · 99424
            33200 / 98432 33403
          </div>
        </header>
        {content}
      </main>
      {(profile || newProfile) && (
        <Profile
          id={profile}
          bridge={bridge}
          refreshStudents={refreshStudents}
          onSaveSuccess={(savedId) => {
            setProfile(savedId);
            setNewProfile(false);
          }}
          close={() => {
            setProfile(null);
            setNewProfile(false);
            refreshStudents();
          }}
        />
      )}
    </div>
  );
}

function Dashboard({
  bridge,
  students,
  openStudent,
}: {
  bridge: HostBridge;
  students: Student[];
  openStudent?: (id: string) => void;
}) {
  const [stats, setStats] = useState<Record<string, any>>({});
  const [monthly, setMonthly] = useState<any>({});
  const [placements, setPlacements] = useState<any>({});
  const now = new Date();
  useLoad(() => bridge.getDashboardStats(), [bridge], setStats);
  useLoad(
    () => bridge.getMonthlyFeeReport(now.getFullYear(), now.getMonth() + 1),
    [bridge],
    setMonthly,
  );
  useLoad(
    () =>
      bridge.getPlacements(
        JSON.stringify({ year: now.getFullYear(), month: now.getMonth() + 1 }),
      ),
    [bridge],
    setPlacements,
  );
  return (
    <section className="p-9">
      <PageHeader
        label="Overview"
        title="Dashboard"
        description="Live operational values from the existing StudentData database."
      />
      <div className="mt-7 grid grid-cols-4 gap-4">
        <Metric
          label="Total students"
          value={String(stats.total_students || 0)}
        />
        <Metric
          label="Total fees"
          value={money(
            students.reduce((n, s) => n + Number(s.total_fee || 0), 0),
          )}
        />
        <Metric
          label="Fees collected"
          value={money(stats.fees_collected_this_month)}
          color="text-blue"
        />
        <Metric
          label="Balance / pending fees"
          value={money(Math.max(0, Number(stats.fees_balance || 0)))}
          color="text-amber-700"
        />
        <Metric
          label="Students placed"
          value={String(stats.students_placed || 0)}
          color="text-emerald-700"
        />
        <Metric
          label="Certificates issued"
          value={String(stats.certificates_issued || 0)}
        />
      </div>
      <div className="mt-7 grid grid-cols-2 gap-5">
        <Card className="p-6">
          <h2 className="font-bold text-navy">This month's fee collection</h2>
          <p className="mt-4 text-lg font-bold text-blue">
            Total Collection: {money(monthly.total_collection)}
          </p>
          <p className="mt-2 text-sm text-slate-600">
            Students Paid: {monthly.students_paid_count || 0}
          </p>
          <p className="mt-2 text-sm text-slate-600">
            Number of Payments: {monthly.num_payments || 0}
          </p>
          <button
            onClick={() =>
              window.dispatchEvent(
                new CustomEvent("navigate-screen", {
                  detail: "Fees & Collections",
                }),
              )
            }
            className="mt-5 rounded-xl border border-line px-4 py-2.5 text-sm font-bold text-blue hover:border-blue"
          >
            Open Fees &amp; Collections
          </button>
        </Card>
        <Card className="p-6">
          <h2 className="font-bold text-navy">This month's placements</h2>
          <p className="mt-4 text-lg font-bold text-emerald-700">
            Students Joined: {placements.total_joined || 0}
          </p>
          <p className="mt-2 text-sm text-slate-600">
            Companies Joined: {placements.total_companies || 0}
          </p>
          <p className="mt-2 text-sm text-slate-600">
            Latest Joined: {placements.records?.[0]?.student_name || "None"}
          </p>
          <button
            onClick={() =>
              window.dispatchEvent(
                new CustomEvent("navigate-screen", { detail: "Placement" }),
              )
            }
            className="mt-5 rounded-xl border border-line px-4 py-2.5 text-sm font-bold text-blue hover:border-blue"
          >
            Open Placement Management
          </button>
        </Card>
      </div>
      <Card className="mt-7 p-5">
        <h2 className="font-bold text-navy">Recent admissions</h2>
        <div className="scrollbar mt-4 overflow-x-auto">
          <table className="w-full min-w-[960px] text-left text-sm">
            <thead>
              <tr className="bg-mist text-xs uppercase text-slate-500">
                {[
                  "Student ID",
                  "Student Name",
                  "Course",
                  "Admission Date",
                  "Fees Paid",
                  "Balance Fees",
                  "Status",
                  "Action",
                ].map((h) => (
                  <th key={h} className="px-4 py-3">
                    {h}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {students.slice(0, 10).map((s) => (
                <tr key={s.student_id} className="border-b border-slate-100">
                  <td className="px-4 py-3">{s.student_id}</td>
                  <td className="min-w-[240px] px-4 py-3 font-semibold">
                    {s.name || "Unnamed student"}
                  </td>
                  <td className="px-4 py-3">{s.course_preferred || "-"}</td>
                  <td className="px-4 py-3">
                    {s.app_date || s.created_at?.slice(0, 10) || "-"}
                  </td>
                  <td className="px-4 py-3">{money(s.paid_amount)}</td>
                  <td className="px-4 py-3">
                    {money(Math.max(0, Number(s.balance_amount || 0)))}
                  </td>
                  <td className="px-4 py-3">{s.status || "Active"}</td>
                  <td className="px-4 py-3">
                    <Button
                      onClick={() => {
                        if (openStudent) {
                          openStudent(s.student_id);
                        } else {
                          window.dispatchEvent(
                            new CustomEvent("open-student", {
                              detail: s.student_id,
                            }),
                          );
                        }
                      }}
                    >
                      View
                    </Button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>
    </section>
  );
}

function Profile({
  id,
  bridge,
  refreshStudents,
  onSaveSuccess,
  close,
}: {
  id: string | null;
  bridge: HostBridge;
  refreshStudents: () => void;
  onSaveSuccess?: (savedId: string) => void;
  close: () => void;
}) {
  const [student, setStudent] = useState<Student>({ student_id: "" });
  const [tab, setTab] = useState(PROFILE_TABS[0]);
  const [pending, setPending] = useState<Payment[]>([]);
  const [saving, setSaving] = useState(false);
  useLoad(
    () =>
      id
        ? bridge.getStudent(id).then((value) => value || { student_id: id })
        : bridge.newStudentId().then((student_id) => ({
            student_id,
            app_date: dateNow(),
            course_preferred: COURSE_PREFERRED_OPTIONS[0],
            total_fee: 0,
          })),
    [bridge, id],
    setStudent,
  );
  const set = (key: string, value: any) =>
    setStudent((current) => ({ ...current, [key]: value }));

  const save = async () => {
    setSaving(true);
    try {
      const result = (await bridge.saveStudent(
        JSON.stringify({
          ...student,
          mobile: String(student.mobile || "").replace(/\D/g, "").slice(0, 10),
          course_preferred:
            student.course_preferred || COURSE_PREFERRED_OPTIONS[0],
          pending_payments: pending,
          placements: student.placements || {},
          hostel: student.hostel || {},
          review: student.review || {},
        }),
      )) as SaveStudentResult | string;

      const normalized =
        typeof result === "string"
          ? { ok: Boolean(result), student_id: result }
          : result;

      if (!normalized.ok || !normalized.student_id) {
        window.alert(`Unable to save student: ${normalized.error || "Unknown error"}`);
        return;
      }

      const savedStudentId = normalized.student_id;
      onSaveSuccess?.(savedStudentId);
      const fresh = await bridge.getStudent(savedStudentId);
      if (fresh) {
        setStudent(fresh);
      } else {
        setStudent((current) => ({
          ...current,
          student_id: savedStudentId,
          mobile: String(current.mobile || "").replace(/\D/g, "").slice(0, 10),
        }));
      }
      setPending([]);

      // Immediately refresh React students list from SQLite
      refreshStudents();

      window.alert(`Student saved successfully.\nStudent ID: ${savedStudentId}`);

      // Stay on form — do NOT close the profile drawer
    } catch (error) {
      window.alert(
        `Unable to save student: ${error instanceof Error ? error.message : String(error)}`,
      );
    } finally {
      setSaving(false);
    }
  };

  const newRegistration = async () => {
    const student_id = await bridge.newStudentId();
    setStudent({
      student_id,
      app_date: dateNow(),
      course_preferred: COURSE_PREFERRED_OPTIONS[0],
      total_fee: 0,
    });
    setPending([]);
    setTab(PROFILE_TABS[0]);
  };

  return (
    <div className="fixed inset-0 z-20 flex justify-end bg-navy/30">
      <div className="h-full w-[min(1000px,96vw)] overflow-y-auto bg-white shadow-2xl">
        <div className="sticky top-0 z-10 border-b border-line bg-white px-7 py-5">
          <div className="flex justify-between">
            <div>
              <p className="text-xs font-bold uppercase tracking-wider text-blue">
                Student application
              </p>
              <h2 className="mt-1 text-2xl font-bold text-navy">
                {student.name || "New registration"}
              </h2>
              <p className="text-sm text-slate-500">{student.student_id}</p>
            </div>
            <button
              onClick={close}
              className="rounded-lg border border-line p-2 text-slate-500"
            >
              <X size={18} />
            </button>
          </div>
          <div className="mt-5 flex flex-wrap gap-1 rounded-xl bg-mist p-1">
            {PROFILE_TABS.map((item) => (
              <button
                key={item}
                onClick={() => setTab(item)}
                className={`rounded-lg px-3 py-2 text-xs font-bold ${tab === item ? "bg-white text-blue shadow-sm" : "text-slate-500"}`}
              >
                {item}
              </button>
            ))}
          </div>
        </div>
        <div className="p-7">
          <div className="mb-6 flex flex-wrap gap-2">
            <Button primary onClick={save}>
              {saving ? "Saving..." : "Save Student"}
            </Button>
            <Button
              onClick={async () => {
                try {
                  let currentId = student.student_id;
                  const saveRes = (await bridge.saveStudent(
                    JSON.stringify({
                      ...student,
                      mobile: String(student.mobile || "").replace(/\D/g, "").slice(0, 10),
                      course_preferred:
                        student.course_preferred || COURSE_PREFERRED_OPTIONS[0],
                      pending_payments: pending,
                      placements: student.placements || {},
                      hostel: student.hostel || {},
                      review: student.review || {},
                    }),
                  )) as SaveStudentResult;

                  if (saveRes?.ok && saveRes?.student_id) {
                    currentId = saveRes.student_id;
                    onSaveSuccess?.(currentId);
                    const fresh = await bridge.getStudent(currentId);
                    if (fresh) setStudent(fresh);
                    setPending([]);
                    refreshStudents();
                  }

                  const res = await bridge.generateStudentPdf(currentId);
                  const pdfRes =
                    typeof res === "string"
                      ? { ok: Boolean(res), path: res }
                      : (res as any);

                  if (pdfRes?.ok && pdfRes?.path) {
                    window.alert(`PDF saved successfully.\nFile location:\n${pdfRes.path}`);
                    await bridge.openFile(pdfRes.path);
                  } else {
                    window.alert(
                      `PDF generation failed: ${pdfRes?.error || "Unknown error"}`,
                    );
                  }
                } catch (err) {
                  window.alert(
                    `PDF error: ${err instanceof Error ? err.message : String(err)}`,
                  );
                }
              }}
            >
              Save PDF
            </Button>
            <Button
              onClick={async () => {
                try {
                  const res = await bridge.printStudent(student.student_id);
                  const printRes =
                    typeof res === "string"
                      ? { ok: Boolean(res) }
                      : (res as any);

                  if (printRes?.ok) {
                    window.alert("Document sent to printer successfully.");
                  } else {
                    window.alert(
                      `Print failed: ${printRes?.error || "Could not send document to printer."}`,
                    );
                  }
                } catch (err) {
                  window.alert(
                    `Print error: ${err instanceof Error ? err.message : String(err)}`,
                  );
                }
              }}
            >
              Print Record
            </Button>
            <Button onClick={newRegistration}>New Registration</Button>
          </div>
          {tab === "Student Details" && (
            <Details bridge={bridge} student={student} set={set} />
          )}
          {tab === "Fees" && (
            <FeesTab
              bridge={bridge}
              student={student}
              pending={pending}
              setPending={setPending}
              set={set}
            />
          )}
          {tab === "Hostel" && (
            <Hostel student={student} set={(value) => set("hostel", value)} />
          )}
          {tab === "Documents" && (
            <Documents bridge={bridge} student={student} />
          )}
          {tab === "Training & Certificate" && (
            <Training bridge={bridge} student={student} set={set} />
          )}
          {tab === "Course Review" && (
            <Review student={student} set={(value) => set("review", value)} />
          )}
          {tab === "Interview & Placement" && (
            <PlacementForm
              student={student}
              set={(value) => set("placements", value)}
            />
          )}
        </div>
      </div>
    </div>
  );
}

function Details({
  bridge,
  student,
  set,
}: {
  bridge: HostBridge;
  student: Student;
  set: (key: string, value: any) => void;
}) {
  const fields: [string, string, string?][] = [
    ["app_no", "Application No"],
    ["app_date", "Application Date", "date"],
    ["batch_no", "Batch Number"],
    ["name", "Student Name"],
    ["father_name", "Father / Guardian"],
    ["sex", "Sex"],
    ["dob", "Date of Birth", "date"],
    ["mobile", "Mobile"],
    ["email", "Email"],
    ["education", "Education"],
    ["branch_preferred", "Branch Preferred"],
    ["batch_preferred", "Batch Preferred"],
    ["hostel_facility", "Hostel Facility"],
    ["payment_preference", "Payment Preference"],
  ];
  const updateMobile = (value: string) =>
    set("mobile", value.replace(/\D/g, "").slice(0, 10));
  return (
    <Card className="p-6">
      <div className="grid grid-cols-[240px_minmax(0,1fr)] gap-6">
        <div className="rounded-xl border border-line bg-mist p-4">
          <div className="text-xs font-bold uppercase tracking-wider text-slate-500">
            Student Photo
          </div>
          <div className="mt-3 flex h-56 items-center justify-center overflow-hidden rounded-lg border border-line bg-white">
            {student.photo_path ? (
              <img
                src={`file:///${student.photo_path.replace(/\\/g, "/")}`}
                alt="Student"
                className="h-full w-full object-contain"
              />
            ) : (
              <span className="text-sm font-semibold text-slate-400">No Photo</span>
            )}
          </div>
          <div className="mt-3 break-all text-xs text-slate-600">
            {student.photo_path || "NIL"}
          </div>
          <div className="mt-4 flex flex-wrap gap-2">
            <Button
              onClick={() =>
                bridge
                  .uploadPhoto(student.student_id)
                  .then((path) => path && set("photo_path", path))
              }
            >
              Upload Photo
            </Button>
            {student.photo_path && (
              <Button onClick={() => set("photo_path", "")}>Remove</Button>
            )}
          </div>
        </div>
        <div>
          <div className="grid grid-cols-2 gap-4">
            {fields.map(([key, label, type]) => (
              <Field
                key={key}
                label={label}
                type={type}
                value={(student as any)[key]}
                onChange={(v) => (key === "mobile" ? updateMobile(v) : set(key, v))}
                inputMode={key === "mobile" ? "numeric" : undefined}
                maxLength={key === "mobile" ? 10 : undefined}
                pattern={key === "mobile" ? "\\d{0,10}" : undefined}
                options={
                  key === "sex"
                    ? ["Male", "Female", "Other"]
                    : key === "branch_preferred"
                      ? ["CNC Lathe", "CNC Machining Centre", "Both"]
                      : key === "batch_preferred"
                        ? ["Full Time", "Part Time", "Weekend"]
                        : key === "hostel_facility"
                          ? ["No", "Yes"]
                          : key === "payment_preference"
                            ? ["Lumpsum", "Installment", "Reg-Fee"]
                            : undefined
                }
              />
            ))}
            <Field
              label="Course Preferred"
              value={student.course_preferred || COURSE_PREFERRED_OPTIONS[0]}
              onChange={(v) => set("course_preferred", v)}
              options={COURSE_PREFERRED_OPTIONS}
            />
          </div>
          <div className="mt-4">
            <Field
              label="Postal Address"
              value={student.address}
              onChange={(v) => set("address", v)}
            />
          </div>
        </div>
      </div>
    </Card>
  );
}

function FeesTab({
  bridge,
  student,
  pending,
  setPending,
  set,
}: {
  bridge: HostBridge;
  student: Student;
  pending: Payment[];
  setPending: (v: Payment[]) => void;
  set: (key: string, value: any) => void;
}) {
  const [payments, setPayments] = useState<Payment[]>([]);
  useLoad(
    () => bridge.getPayments(student.student_id),
    [bridge, student.student_id],
    setPayments,
  );
  const add = () =>
    setPending([
      ...pending,
      { payment_date: dateNow(), amount: 0, payment_mode: "Cash" },
    ]);
  return (
    <div className="space-y-5">
      <Card className="p-6">
        <Field
          label="Total Training Fees"
          type="number"
          value={student.total_fee}
          onChange={(value) => set("total_fee", Number(value || 0))}
        />
      </Card>
      <div className="grid grid-cols-3 gap-4">
        <Metric label="Total fees" value={money(student.total_fee)} />
        <Metric
          label="Paid"
          value={money(student.paid_amount)}
          color="text-blue"
        />
        <Metric
          label="Balance fees"
          value={money(student.balance_amount)}
          color="text-amber-700"
        />
      </div>
      <Card className="p-6">
        <div className="flex justify-between">
          <h3 className="font-bold text-navy">Payment history</h3>
          <Button onClick={add}>+ Add payment</Button>
        </div>
        <div className="mt-4 space-y-3">
          {[
            ...pending.map((p, i) => ({ ...p, pending: true, index: i })),
            ...payments,
          ].map((p: any, i) => (
            <div
              key={i}
              className="grid grid-cols-5 gap-3 rounded-xl bg-mist p-3"
            >
              <Field
                label="Date"
                type="date"
                value={p.payment_date}
                onChange={(v) =>
                  p.pending &&
                  setPending(
                    pending.map((x, n) =>
                      n === p.index ? { ...x, payment_date: v } : x,
                    ),
                  )
                }
              />
              <Field
                label="Amount"
                type="number"
                value={p.amount}
                onChange={(v) =>
                  p.pending &&
                  setPending(
                    pending.map((x, n) =>
                      n === p.index ? { ...x, amount: Number(v) } : x,
                    ),
                  )
                }
              />
              <Field
                label="Mode"
                value={p.payment_mode}
                options={["Cash", "UPI", "Bank Transfer", "Card", "Other"]}
                onChange={(v) =>
                  p.pending &&
                  setPending(
                    pending.map((x, n) =>
                      n === p.index ? { ...x, payment_mode: v } : x,
                    ),
                  )
                }
              />
              <Field
                label="Receipt"
                value={p.receipt_no}
                onChange={(v) =>
                  p.pending &&
                  setPending(
                    pending.map((x, n) =>
                      n === p.index ? { ...x, receipt_no: v } : x,
                    ),
                  )
                }
              />
              <Field
                label="Remarks"
                value={p.remarks}
                onChange={(v) =>
                  p.pending &&
                  setPending(
                    pending.map((x, n) =>
                      n === p.index ? { ...x, remarks: v } : x,
                    ),
                  )
                }
              />
            </div>
          ))}
        </div>
      </Card>
    </div>
  );
}

function Hostel({ student, set }: { student: Student; set: (v: any) => void }) {
  const h = student.hostel || {};
  const change = (k: string, v: string) => set({ ...h, [k]: v });
  return (
    <Card className="grid grid-cols-2 gap-4 p-6">
      <Field
        label="Hostel Required"
        value={String(h.hostel_required || "No")}
        options={["No", "Yes"]}
        onChange={(v) => change("hostel_required", v)}
      />
      <Field
        label="Joining Date"
        type="date"
        value={String(h.joining_date || "")}
        onChange={(v) => change("joining_date", v)}
      />
      <Field
        label="Hostel Fee"
        value={String(h.hostel_fee || 0)}
        onChange={(v) => change("hostel_fee", v)}
      />
      <Field
        label="Hostel Paid"
        value={String(h.hostel_paid || 0)}
        onChange={(v) => change("hostel_paid", v)}
      />
      <Field
        label="Last Payment Date"
        type="date"
        value={String(h.last_payment_date || "")}
        onChange={(v) => change("last_payment_date", v)}
      />
      <Field
        label="Remarks"
        value={String(h.remarks || "")}
        onChange={(v) => change("remarks", v)}
      />
    </Card>
  );
}

function TrainingFields({
  student,
  set,
}: {
  student: Student;
  set: (key: string, value: any) => void;
}) {
  return (
    <Card className="grid grid-cols-2 gap-4 p-6">
      <Field
        label="Course Start Date"
        type="date"
        value={student.course_start_date}
        onChange={(v) => set("course_start_date", v)}
      />
      <Field
        label="Course Completion Date"
        type="date"
        value={student.course_end_date}
        onChange={(v) => set("course_end_date", v)}
      />
      <Field
        label="Status"
        options={["Active", "Completed", "Discontinued", "On Hold"]}
        value={student.status || "Active"}
        onChange={(v) => set("status", v)}
      />
      <Field
        label="Certificate Issued"
        options={["No", "Yes"]}
        value={student.cert_issued || "No"}
        onChange={(v) => set("cert_issued", v)}
      />
      <Field
        label="Certificate Issue Date"
        type="date"
        value={student.cert_date}
        onChange={(v) => set("cert_date", v)}
      />
      <Field
        label="Certificate Number"
        value={student.cert_no}
        onChange={(v) => set("cert_no", v)}
      />
    </Card>
  );
}

function Training({
  bridge,
  student,
  set,
}: {
  bridge: HostBridge;
  student: Student;
  set: (key: string, value: any) => void;
}) {
  const [files, setFiles] = useState<StoredFile[]>([]);
  const refresh = () =>
    bridge.listCertificates(student.student_id).then(setFiles);
  useLoad(refresh, [bridge, student.student_id], () => undefined);
  return (
    <div className="space-y-5">
      <TrainingFields student={student} set={set} />
      <FileLists
        categories={{ "Certificate Copy": files }}
        bridge={bridge}
        studentId={student.student_id}
        refresh={refresh}
        kind="certificate"
      />
    </div>
  );
}

function Review({ student, set }: { student: Student; set: (v: any) => void }) {
  const r = student.review || {};
  const change = (k: string, v: string) => set({ ...r, [k]: v });
  return (
    <Card className="grid grid-cols-2 gap-4 p-6">
      <Field
        label="Review Posted"
        options={["No", "Yes"]}
        value={String(r.review_posted || "No")}
        onChange={(v) => change("review_posted", v)}
      />
      <Field
        label="Review Date"
        type="date"
        value={String(r.review_date || "")}
        onChange={(v) => change("review_date", v)}
      />
      <Field
        label="Platform"
        options={["Google", "Facebook", "Justdial", "Other"]}
        value={String(r.platform || "Google")}
        onChange={(v) => change("platform", v)}
      />
      <Field
        label="Review Link"
        value={String(r.review_link || "")}
        onChange={(v) => change("review_link", v)}
      />
      <Field
        label="Remarks"
        value={String(r.remarks || "")}
        onChange={(v) => change("remarks", v)}
      />
    </Card>
  );
}

function PlacementForm({
  student,
  set,
}: {
  student: Student;
  set: (v: any) => void;
}) {
  const placements = student.placements || {};
  return (
    <div className="space-y-4">
      {[1, 2, 3].map((n) => {
        const p: Placement = placements[String(n)] || {};
        const change = (k: string, v: string) =>
          set({ ...placements, [n]: { ...p, [k]: v } });
        return (
          <Card key={n} className="p-6">
            <h3 className="font-bold text-navy">Company {n}</h3>
            <div className="mt-4 grid grid-cols-2 gap-4">
              <Field
                label="Interview Attended"
                options={["No", "Yes"]}
                value={p.interview_attended || "No"}
                onChange={(v) => change("interview_attended", v)}
              />
              <Field
                label="Interview Date"
                type="date"
                value={p.interview_date || ""}
                onChange={(v) => change("interview_date", v)}
              />
              <Field
                label="Company Name"
                value={p.company_name || ""}
                onChange={(v) => change("company_name", v)}
              />
              <Field
                label="Interview Result"
                value={p.interview_result || ""}
                onChange={(v) => change("interview_result", v)}
              />
              <Field
                label="Joined Company?"
                options={["No", "Yes"]}
                value={p.joined || "No"}
                onChange={(v) => change("joined", v)}
              />
              <Field
                label="Joined Date"
                type="date"
                value={p.joined_date || ""}
                onChange={(v) => change("joined_date", v)}
              />
              <Field
                label="Monthly Salary"
                value={p.salary || ""}
                onChange={(v) => change("salary", v)}
              />
              <Field
                label="Designation / Position"
                value={p.position || ""}
                onChange={(v) => change("position", v)}
              />
            </div>
          </Card>
        );
      })}
    </div>
  );
}

function Documents({
  bridge,
  student,
}: {
  bridge: HostBridge;
  student: Student;
}) {
  const [docs, setDocs] = useState<Record<string, StoredFile[]>>({});
  const refresh = () => bridge.listDocuments(student.student_id).then(setDocs);
  useLoad(refresh, [bridge, student.student_id], () => undefined);
  return (
    <FileLists
      categories={Object.fromEntries(
        DOC_TYPES.map((type) => [type, docs[type] || []]),
      )}
      bridge={bridge}
      studentId={student.student_id}
      refresh={refresh}
      kind="document"
    />
  );
}

function FileLists({
  categories,
  bridge,
  studentId,
  refresh,
  kind,
}: {
  categories: Record<string, StoredFile[]>;
  bridge: HostBridge;
  studentId: string;
  refresh: () => void;
  kind: "document" | "certificate";
}) {
  return (
    <div className="space-y-4">
      {Object.entries(categories).map(([category, files]) => (
        <Card key={category}>
          <div className="flex flex-wrap justify-between gap-3 border-b border-line bg-mist px-5 py-4">
            <div>
              <h3 className="font-bold text-navy">{category}</h3>
              <span className="text-xs text-slate-500">
                {files.length
                  ? `Uploaded · ${files.length} file${files.length > 1 ? "s" : ""}`
                  : "Not uploaded"}
              </span>
            </div>
            <Button
              primary
              onClick={() =>
                (kind === "document"
                  ? bridge.uploadDocument(studentId, category)
                  : bridge.uploadCertificate(studentId)
                ).then(refresh)
              }
            >
              + Upload {kind === "document" ? "file" : "certificate"}
            </Button>
          </div>
          {files.map((file, i) => (
            <div
              key={`${file.path}-${i}`}
              className="flex flex-wrap items-center gap-3 border-b border-slate-100 px-5 py-4 last:border-0"
            >
              <div
                className="min-w-[240px] flex-1 text-sm font-semibold"
                title={file.path}
              >
                {file.name}
                {!file.exists && (
                  <span className="ml-2 text-xs text-red-600">
                    File missing
                  </span>
                )}
              </div>
              <Button onClick={() => bridge.openFile(file.path)}>Open</Button>
              <Button onClick={() => bridge.openFolder(file.path)}>
                Folder
              </Button>
              <Button
                onClick={() =>
                  (kind === "document"
                    ? bridge.replaceDocument(studentId, category, i)
                    : bridge.replaceCertificate(studentId, i)
                  ).then(refresh)
                }
              >
                Replace
              </Button>
              <Button
                danger
                onClick={() =>
                  (kind === "document"
                    ? bridge.removeDocument(studentId, category, i)
                    : bridge.removeCertificate(studentId, i)
                  ).then(refresh)
                }
              >
                Remove
              </Button>
            </div>
          ))}
        </Card>
      ))}
    </div>
  );
}

function Fees({
  bridge,
  students,
  refreshStudents,
}: {
  bridge: HostBridge;
  students: Student[];
  refreshStudents: () => void;
}) {
  const [report, setReport] = useState<any>({});
  const currYear = new Date().getFullYear();
  const currMonth = new Date().getMonth() + 1;

  const [inputYear, setInputYear] = useState(currYear);
  const [inputMonth, setInputMonth] = useState(currMonth);

  const [appliedYear, setAppliedYear] = useState(currYear);
  const [appliedMonth, setAppliedMonth] = useState(currMonth);

  const [selectedStudentForHistory, setSelectedStudentForHistory] = useState<Student | null>(null);
  const [studentPayments, setStudentPayments] = useState<Payment[]>([]);

  useLoad(
    () => bridge.getMonthlyFeeReport(appliedYear, appliedMonth),
    [bridge, appliedYear, appliedMonth],
    setReport,
  );

  const MONTH_NAMES = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December"
  ];

  const handleApplyFilter = () => {
    setAppliedYear(inputYear);
    setAppliedMonth(inputMonth);
  };

  const openHistory = async (student: Student) => {
    setSelectedStudentForHistory(student);
    const payments = await bridge.getPayments(student.student_id);
    setStudentPayments(payments);
  };

  const closeHistory = () => {
    setSelectedStudentForHistory(null);
    setStudentPayments([]);
  };

  const [receiptModal, setReceiptModal] = useState<any>(null);

  return (
    <section className="p-9">
      <PageHeader
        label="Collections"
        title="Fees & collections"
        description="Payment-date reporting and student balances."
      />
      {/* Fee Summary Cards */}
      {(() => {
        const totalFees = students.reduce((sum, s) => sum + Number(s.total_fee || 0), 0);
        const feesCollected = students.reduce((sum, s) => sum + Number(s.paid_amount || 0), 0);
        const balanceFees = Math.max(0, totalFees - feesCollected);
        const monthCollected = Number(report?.total_collection || report?.total_collected || 0);

        return (
          <div className="mt-7 grid grid-cols-2 md:grid-cols-4 gap-4">
            <Metric label="TOTAL FEES (ALL TIME)" value={money(totalFees)} />
            <Metric label="FEES COLLECTED" value={money(feesCollected)} color="text-blue" />
            <Metric label="BALANCE FEES" value={money(balanceFees)} color="text-amber-700" />
            <Metric
              label={`${MONTH_NAMES[appliedMonth - 1]?.toUpperCase() || ""} ${appliedYear} COLLECTION`}
              value={money(monthCollected)}
              color="text-emerald-600"
            />
          </div>
        );
      })()}
      <div className="mt-7 flex flex-wrap items-end gap-3">
        <div>
          <label className="mb-1 block text-xs font-bold uppercase text-slate-600">Year</label>
          <input
            type="number"
            value={inputYear}
            onChange={(e) => setInputYear(Number(e.target.value))}
            className="h-10 w-28 rounded-xl border border-line bg-white px-3 text-sm font-semibold outline-none focus:border-blue"
          />
        </div>
        <div>
          <label className="mb-1 block text-xs font-bold uppercase text-slate-600">Month</label>
          <select
            value={inputMonth}
            onChange={(e) => setInputMonth(Number(e.target.value))}
            className="h-10 w-48 rounded-xl border border-line bg-white px-3 text-sm font-semibold outline-none focus:border-blue"
          >
            {MONTH_NAMES.map((name, idx) => (
              <option key={name} value={idx + 1}>
                {idx + 1} - {name}
              </option>
            ))}
          </select>
        </div>
        <Button primary onClick={handleApplyFilter}>
          Apply Filter
        </Button>
      </div>
      <Card className="mt-6 p-5">
        <h2 className="mb-4 text-lg font-bold text-navy">Student Fees &amp; Collections Directory</h2>
        <div className="scrollbar overflow-x-auto">
          <table className="w-full min-w-[1000px] text-left text-sm">
            <thead>
              <tr className="bg-mist text-xs font-bold uppercase tracking-wider text-slate-600">
                <th className="border-b border-line px-4 py-3">Student ID</th>
                <th className="border-b border-line px-4 py-3">Student Name</th>
                <th className="border-b border-line px-4 py-3">Total Fees</th>
                <th className="border-b border-line px-4 py-3">Amount Paid</th>
                <th className="border-b border-line px-4 py-3">Balance Fees</th>
                <th className="border-b border-line px-4 py-3">Payment History</th>
              </tr>
            </thead>
            <tbody>
              {students.map((s) => {
                const totalFee = Number(s.total_fee || 0);
                const paidAmount = Number(s.paid_amount || 0);
                const balanceAmount = Math.max(0, totalFee - paidAmount);
                return (
                  <tr key={s.student_id} className="border-b border-slate-100 hover:bg-blue-50/40">
                    <td className="px-4 py-3.5 font-bold text-navy">{s.student_id}</td>
                    <td className="px-4 py-3.5 font-semibold text-slate-800">{s.name || "Unnamed student"}</td>
                    <td className="px-4 py-3.5 font-medium">{money(totalFee)}</td>
                    <td className="px-4 py-3.5 font-medium text-blue">{money(paidAmount)}</td>
                    <td className="px-4 py-3.5 font-semibold text-amber-700">{money(balanceAmount)}</td>
                    <td className="px-4 py-3.5">
                      <Button primary onClick={() => openHistory(s)}>
                        View Payment History
                      </Button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </Card>

      {/* Payment History Modal */}
      {selectedStudentForHistory && (
        <div className="fixed inset-0 z-30 flex items-center justify-center bg-navy/40 p-4">
          <div className="w-full max-w-4xl rounded-2xl bg-white p-6 shadow-2xl">
            <div className="flex items-start justify-between border-b border-line pb-4">
              <div>
                <span className="text-xs font-bold uppercase tracking-wider text-blue">Payment Transactions</span>
                <h3 className="mt-1 text-xl font-bold text-navy">
                  {selectedStudentForHistory.name} ({selectedStudentForHistory.student_id})
                </h3>
                <div className="mt-2 flex gap-4 text-xs font-semibold text-slate-600">
                  <span>Total Fees: {money(selectedStudentForHistory.total_fee)}</span>
                  <span>Amount Paid: {money(selectedStudentForHistory.paid_amount)}</span>
                  <span className="text-amber-700">
                    Balance Fees: {money(Math.max(0, Number(selectedStudentForHistory.total_fee || 0) - Number(selectedStudentForHistory.paid_amount || 0)))}
                  </span>
                </div>
              </div>
              <button onClick={closeHistory} className="rounded-lg border border-line p-2 text-slate-500 hover:bg-slate-100">
                <X size={18} />
              </button>
            </div>

            <div className="mt-5 max-h-[400px] overflow-y-auto">
              <table className="w-full text-left text-sm">
                <thead>
                  <tr className="bg-mist text-xs font-bold uppercase tracking-wider text-slate-600">
                    <th className="border-b border-line px-4 py-3">Payment Number</th>
                    <th className="border-b border-line px-4 py-3">Amount Paid</th>
                    <th className="border-b border-line px-4 py-3">Payment Date</th>
                    <th className="border-b border-line px-4 py-3">Payment Mode</th>
                    <th className="border-b border-line px-4 py-3">Receipt Number</th>
                    <th className="border-b border-line px-4 py-3">Remarks</th>
                    <th className="border-b border-line px-4 py-3">Action</th>
                  </tr>
                </thead>
                <tbody>
                  {studentPayments.length > 0 ? (
                    studentPayments.map((p, index) => (
                      <tr key={index} className="border-b border-slate-100 hover:bg-mist/50">
                        <td className="px-4 py-3 font-semibold text-slate-700">Payment {index + 1}</td>
                        <td className="px-4 py-3 font-bold text-blue">{money(p.amount)}</td>
                        <td className="px-4 py-3 text-slate-600">{p.payment_date || "-"}</td>
                        <td className="px-4 py-3 text-slate-600">{p.payment_mode || "Cash"}</td>
                        <td className="px-4 py-3 text-slate-600">{p.receipt_no || "-"}</td>
                        <td className="px-4 py-3 text-slate-600">{p.remarks || "-"}</td>
                        <td className="px-4 py-3">
                          <Button
                            primary
                            onClick={() => {
                              const payload = JSON.stringify({
                                student_id: selectedStudentForHistory.student_id,
                                student_name: selectedStudentForHistory.name,
                                student_address: selectedStudentForHistory.address || "",
                                course: selectedStudentForHistory.course_preferred || "CNC TRAINING COURSE",
                                amount: String(p.amount || ""),
                                payment_date: p.payment_date,
                                payment_mode: p.payment_mode || "CASH",
                                receipt_no: p.receipt_no,
                                towards: p.remarks || selectedStudentForHistory.course_preferred || "ADMISSION FEE – CNC TRAINING COURSE",
                              });
                              bridge.launchReceiptApp(payload);
                            }}
                          >
                            Generate Receipt
                          </Button>
                        </td>
                      </tr>
                    ))
                  ) : (
                    <tr>
                      <td colSpan={7} className="px-4 py-8 text-center text-slate-500">
                        No payment records found for this student.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>

            <div className="mt-6 flex justify-end border-t border-line pt-4">
              <Button onClick={closeHistory}>Close</Button>
            </div>
          </div>
        </div>
      )}

      {/* Receipt Modal */}
      {receiptModal !== null && (
        <ReceiptModal
          bridge={bridge}
          initialData={receiptModal}
          onClose={() => setReceiptModal(null)}
          onSaved={() => {
            if (selectedStudentForHistory) openHistory(selectedStudentForHistory);
            refreshStudents();
          }}
        />
      )}
    </section>
  );
}

// ============================================================
//  ReceiptModal — Full A5 Landscape Receipt (CSS-positioned)
// ============================================================

// Amount in words (client-side mirror of Python amount_words)
function amountInWords(n: number): string {
  try { n = Math.round(n); } catch { return "Rupees Zero Only"; }
  const ones = ["","One","Two","Three","Four","Five","Six","Seven","Eight","Nine","Ten",
    "Eleven","Twelve","Thirteen","Fourteen","Fifteen","Sixteen","Seventeen","Eighteen","Nineteen"];
  const tens = ["","","Twenty","Thirty","Forty","Fifty","Sixty","Seventy","Eighty","Ninety"];
  function chunk(x: number): string {
    const p: string[] = [];
    if (x >= 100) { p.push(ones[Math.floor(x/100)], "Hundred"); x %= 100; if (x) p.push("and"); }
    if (x >= 20) { p.push(tens[Math.floor(x/10)]); x %= 10; if (x) p.push(ones[x]); }
    else if (x) p.push(ones[x]);
    return p.join(" ");
  }
  if (n <= 0) return "Rupees Zero Only";
  const parts: string[] = [];
  const crore = Math.floor(n / 10000000); n %= 10000000;
  const lakh  = Math.floor(n / 100000);   n %= 100000;
  const thou  = Math.floor(n / 1000);     n %= 1000;
  if (crore) parts.push(chunk(crore), "Crore");
  if (lakh)  parts.push(chunk(lakh),  "Lakh");
  if (thou)  parts.push(chunk(thou),  "Thousand");
  if (n)     parts.push(chunk(n));
  return "Rupees " + parts.join(" ") + " Only";
}

const PAYMENT_MODES = ["CASH", "UPI", "GPAY", "PHONEPE", "NEFT", "RTGS", "CHEQUE", "DD", "ONLINE"];

interface ReceiptFormData {
  receipt_no: string;
  date: string;
  student_id: string;
  student: string;
  student_address: string;
  amount: string;
  amount_words: string;
  towards: string;
  payment_mode: string;
}

function ReceiptModal({
  bridge,
  initialData,
  onClose,
  onSaved,
}: {
  bridge: HostBridge;
  initialData?: Partial<ReceiptFormData & { payment_date?: string; student_name?: string; name?: string; remarks?: string; course?: string }>;
  onClose: () => void;
  onSaved?: () => void;
}) {
  const todayStr = new Date().toLocaleDateString("en-GB").split("/").join("-"); // DD-MM-YYYY

  const [form, setForm] = useState<ReceiptFormData>({
    receipt_no: initialData?.receipt_no || "",
    date: initialData?.date || initialData?.payment_date || todayStr,
    student_id: initialData?.student_id || "",
    student: initialData?.student || initialData?.student_name || initialData?.name || "",
    student_address: initialData?.student_address || "",
    amount: String(initialData?.amount || ""),
    amount_words: initialData?.amount_words || "",
    towards: initialData?.towards || initialData?.remarks || initialData?.course || "ADMISSION FEE – CNC TRAINING COURSE",
    payment_mode: (initialData?.payment_mode || "CASH").toUpperCase(),
  });

  const [studentQuery, setStudentQuery] = useState(form.student);
  const [suggestions, setSuggestions] = useState<{ student_id: string; name: string; address?: string }[]>([]);
  const [showSuggestions, setShowSuggestions] = useState(false);
  const [saving, setSaving] = useState(false);
  const [pdfBusy, setPdfBusy] = useState(false);
  const [printBusy, setPrintBusy] = useState(false);
  const [statusMsg, setStatusMsg] = useState("");

  // Load a new receipt number if none provided
  useEffect(() => {
    if (!form.receipt_no) {
      bridge.getNextReceiptNo().then((no: string) => {
        setForm((f) => ({ ...f, receipt_no: no || "NPC/26-27/1001" }));
      });
    }
  }, []);

  // Student autocomplete
  useEffect(() => {
    if (studentQuery.length < 1) { setSuggestions([]); return; }
    const t = setTimeout(() => {
      bridge.listStudents(studentQuery).then((list) => {
        setSuggestions(
          list.map((s) => ({
            student_id: s.student_id,
            name: s.name || "",
            address: s.address || "",
          }))
        );
        setShowSuggestions(true);
      });
    }, 200);
    return () => clearTimeout(t);
  }, [studentQuery, bridge]);

  const setField = (key: keyof ReceiptFormData, value: string) => {
    setForm((f) => {
      const next = { ...f, [key]: value };
      if (key === "amount") {
        const val = parseFloat(value.replace(/,/g, "").replace("₹", "").trim());
        next.amount_words = (!isNaN(val) && val > 0) ? amountInWords(val) : "";
      }
      return next;
    });
  };

  const selectStudent = (s: { student_id: string; name: string; address?: string }) => {
    setForm((f) => ({
      ...f,
      student_id: s.student_id,
      student: s.name.toUpperCase(),
      student_address: (s.address || "").toUpperCase(),
    }));
    setStudentQuery(s.name);
    setShowSuggestions(false);
  };

  const buildPayload = () => ({
    receipt_no: form.receipt_no.trim(),
    date: form.date.trim(),
    student_id: form.student_id.trim(),
    student: form.student.trim().toUpperCase(),
    student_address: form.student_address.trim().toUpperCase(),
    amount: parseFloat(form.amount.replace(/,/g, "").replace("₹", "").trim()) || 0,
    amount_words: form.amount_words.trim(),
    towards: form.towards.trim().toUpperCase(),
    payment_mode: form.payment_mode.trim().toUpperCase(),
    address: form.student_address.trim().toUpperCase(),
  });

  const handleSave = async () => {
    setSaving(true);
    setStatusMsg("");
    try {
      const res = await bridge.saveReceiptRecord(JSON.stringify(buildPayload()));
      if (res.ok) {
        setStatusMsg("Receipt saved successfully.");
        onSaved?.();
      } else {
        setStatusMsg(`Error: ${res.error || "Failed to save receipt"}`);
      }
    } catch (e: any) {
      setStatusMsg(`Error: ${e?.message || String(e)}`);
    } finally {
      setSaving(false);
    }
  };

  const handlePdf = async () => {
    setPdfBusy(true);
    setStatusMsg("");
    try {
      const res = await bridge.generateReceiptPdf(JSON.stringify(buildPayload()));
      if (res.ok && res.path) {
        setStatusMsg(`PDF saved: ${res.path}`);
        await bridge.openFile(res.path);
      } else {
        setStatusMsg(`PDF error: ${res.error || "Failed"}`);
      }
    } catch (e: any) {
      setStatusMsg(`PDF error: ${e?.message || String(e)}`);
    } finally {
      setPdfBusy(false);
    }
  };

  const handlePrint = async () => {
    setPrintBusy(true);
    setStatusMsg("");
    try {
      const res = await bridge.printReceiptPdf(JSON.stringify(buildPayload()));
      if (res.ok) {
        setStatusMsg("Sent to printer.");
      } else {
        setStatusMsg(`Print error: ${res.error || "Failed"}`);
      }
    } catch (e: any) {
      setStatusMsg(`Print error: ${e?.message || String(e)}`);
    } finally {
      setPrintBusy(false);
    }
  };

  // Preview computed values
  const previewAmount = (() => {
    const v = parseFloat(form.amount.replace(/,/g, "").replace("₹", "").trim());
    return isNaN(v) || v <= 0 ? "" : `${v.toLocaleString("en-IN")}/-`;
  })();

  return (
    <div
      style={{
        position: "fixed", inset: 0, zIndex: 50,
        background: "rgba(10,26,50,0.65)",
        display: "flex", alignItems: "center", justifyContent: "center",
        padding: "16px", backdropFilter: "blur(4px)",
      }}
    >
      <div
        style={{
          background: "#f0f5fc",
          borderRadius: "20px",
          boxShadow: "0 24px 80px rgba(7,78,145,0.25)",
          width: "min(1340px, 98vw)",
          maxHeight: "97vh",
          overflowY: "auto",
          display: "flex",
          flexDirection: "column",
        }}
      >
        {/* Header */}
        <div style={{
          background: "linear-gradient(135deg, #0562b9 0%, #074e91 100%)",
          borderRadius: "20px 20px 0 0",
          padding: "18px 28px",
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
        }}>
          <div>
            <div style={{ fontSize: 11, fontWeight: 700, letterSpacing: "0.18em", textTransform: "uppercase", color: "rgba(255,255,255,0.7)", marginBottom: 4 }}>
              New Premier Training Centre
            </div>
            <div style={{ fontSize: 20, fontWeight: 800, color: "#fff" }}>
              Generate Receipt
            </div>
          </div>
          <button
            onClick={onClose}
            style={{ background: "rgba(255,255,255,0.15)", border: "none", borderRadius: 10, width: 36, height: 36, display: "flex", alignItems: "center", justifyContent: "center", cursor: "pointer", color: "#fff" }}
          >
            <X size={18} />
          </button>
        </div>

        {/* Body: two columns — Form | Preview */}
        <div style={{ display: "flex", gap: 20, padding: "20px 24px", flexWrap: "wrap" }}>

          {/* LEFT: Form */}
          <div style={{ flex: "0 0 320px", minWidth: 280, display: "flex", flexDirection: "column", gap: 12 }}>

            {/* Receipt No + Date */}
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10 }}>
              <div>
                <label style={lbl}>Receipt No.</label>
                <input style={inp} value={form.receipt_no} onChange={(e) => setField("receipt_no", e.target.value)} />
              </div>
              <div>
                <label style={lbl}>Date</label>
                <input style={inp} value={form.date} onChange={(e) => setField("date", e.target.value)} placeholder="DD-MM-YYYY" />
              </div>
            </div>

            {/* Student Search */}
            <div style={{ position: "relative" }}>
              <label style={lbl}>Student Name (search & select)</label>
              <div style={{ position: "relative" }}>
                <Search style={{ position: "absolute", left: 10, top: "50%", transform: "translateY(-50%)", color: "#94a3b8" }} size={16} />
                <input
                  style={{ ...inp, paddingLeft: 32 }}
                  value={studentQuery}
                  placeholder="Type name or ID to search…"
                  onChange={(e) => {
                    setStudentQuery(e.target.value);
                    setField("student", e.target.value);
                  }}
                  onFocus={() => studentQuery.length > 0 && setShowSuggestions(true)}
                  onBlur={() => setTimeout(() => setShowSuggestions(false), 200)}
                />
              </div>
              {showSuggestions && suggestions.length > 0 && (
                <div style={{
                  position: "absolute", top: "100%", left: 0, right: 0, zIndex: 60,
                  background: "#fff", border: "1px solid #cbd8e7", borderRadius: 10,
                  boxShadow: "0 8px 24px rgba(7,78,145,0.12)", maxHeight: 180, overflowY: "auto",
                }}>
                  {suggestions.map((s) => (
                    <div
                      key={s.student_id}
                      onMouseDown={(e) => {
                        e.preventDefault();
                        selectStudent(s);
                      }}
                      style={{
                        padding: "9px 14px", cursor: "pointer", fontSize: 13,
                        borderBottom: "1px solid #f0f5fc",
                        display: "flex", justifyContent: "space-between", alignItems: "center",
                      }}
                      onMouseEnter={(e) => (e.currentTarget.style.background = "#eff7ff")}
                      onMouseLeave={(e) => (e.currentTarget.style.background = "#fff")}
                    >
                      <span style={{ fontWeight: 700, color: "#074e91" }}>{s.name}</span>
                      <span style={{ fontSize: 11, color: "#64748b" }}>{s.student_id}</span>
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Student ID */}
            <div>
              <label style={lbl}>Student ID</label>
              <input style={inp} value={form.student_id} onChange={(e) => setField("student_id", e.target.value)} />
            </div>

            {/* Address */}
            <div>
              <label style={lbl}>Address</label>
              <input style={inp} value={form.student_address} onChange={(e) => setField("student_address", e.target.value)} placeholder="City / District" />
            </div>

            {/* Amount */}
            <div>
              <label style={lbl}>Amount (₹)</label>
              <input style={inp} type="number" min="0" step="1" value={form.amount} onChange={(e) => setField("amount", e.target.value)} placeholder="e.g. 5000" />
            </div>

            {/* Amount in Words (auto-filled, editable) */}
            <div>
              <label style={lbl}>Amount in Words</label>
              <input style={inp} value={form.amount_words} onChange={(e) => setField("amount_words", e.target.value)} />
            </div>

            {/* Towards */}
            <div>
              <label style={lbl}>Towards (Purpose)</label>
              <input style={inp} value={form.towards} onChange={(e) => setField("towards", e.target.value)} />
            </div>

            {/* Payment Mode */}
            <div>
              <label style={lbl}>Payment Mode</label>
              <select
                style={{ ...inp, height: 40 }}
                value={form.payment_mode}
                onChange={(e) => setField("payment_mode", e.target.value)}
              >
                {PAYMENT_MODES.map((m) => <option key={m}>{m}</option>)}
              </select>
            </div>

            {/* Status message */}
            {statusMsg && (
              <div style={{
                fontSize: 12, fontWeight: 600, padding: "8px 12px", borderRadius: 8,
                background: statusMsg.startsWith("Error") || statusMsg.startsWith("PDF error") || statusMsg.startsWith("Print error") ? "#fef2f2" : "#ecfdf5",
                color: statusMsg.startsWith("Error") || statusMsg.startsWith("PDF error") || statusMsg.startsWith("Print error") ? "#991b1b" : "#065f46",
                border: `1px solid ${statusMsg.startsWith("Error") || statusMsg.startsWith("PDF error") || statusMsg.startsWith("Print error") ? "#fca5a5" : "#a7f3d0"}`,
              }}>
                {statusMsg}
              </div>
            )}

            {/* Action Buttons */}
            <div style={{ display: "flex", flexDirection: "column", gap: 8, marginTop: 4 }}>
              <button
                onClick={handleSave}
                disabled={saving}
                style={{ ...btnPrimary, opacity: saving ? 0.7 : 1 }}
              >
                {saving ? "Saving…" : "Save Receipt"}
              </button>
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 6 }}>
                <button onClick={handlePdf} disabled={pdfBusy} style={{ ...btnSecondary, fontSize: 12, opacity: pdfBusy ? 0.7 : 1 }}>
                  {pdfBusy ? "Generating…" : "Save PDF"}
                </button>
                <button onClick={handlePrint} disabled={printBusy} style={{ ...btnSecondary, fontSize: 12, opacity: printBusy ? 0.7 : 1 }}>
                  {printBusy ? "Printing…" : "Print"}
                </button>
                <button
                  onClick={() => {
                    bridge.getNextReceiptNo().then((no: string) => {
                      setForm({
                        receipt_no: no || "NPC/26-27/1001",
                        date: todayStr,
                        student_id: "",
                        student: "",
                        student_address: "",
                        amount: "",
                        amount_words: "",
                        towards: "ADMISSION FEE – CNC TRAINING COURSE",
                        payment_mode: "CASH",
                      });
                      setStudentQuery("");
                      setStatusMsg("");
                    });
                  }}
                  style={{ ...btnSecondary, fontSize: 12, background: "#f8fafc" }}
                >
                  New
                </button>
              </div>
            </div>
          </div>

          {/* RIGHT: A5 Landscape Receipt Preview */}
          <div style={{ flex: "1 1 560px", minWidth: 360 }}>
            <div style={{ fontSize: 11, fontWeight: 700, letterSpacing: "0.15em", textTransform: "uppercase", color: "#64748b", marginBottom: 8 }}>
              Live Preview · A5 Landscape (210 × 148 mm)
            </div>
            <div className="receipt-container" style={{ maxWidth: "100%" }}>
              {form.receipt_no && (
                <span className="receipt-number">{form.receipt_no}</span>
              )}
              {form.date && (
                <span className="receipt-date">{form.date}</span>
              )}

              {form.student && (
                <span className="receipt-student-name">{form.student.toUpperCase()}</span>
              )}
              {form.student_address && (
                <span className="receipt-student-address">{form.student_address.toUpperCase()}</span>
              )}
              {previewAmount && (
                <span className="receipt-amount">{previewAmount}</span>
              )}
              {form.amount_words && (
                <span className="receipt-amount-words">{form.amount_words}</span>
              )}
              {form.towards && (
                <span className="receipt-purpose">{form.towards.toUpperCase()}</span>
              )}
              {form.payment_mode && (
                <span className="receipt-payment-mode">{form.payment_mode.toUpperCase()}</span>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

// Shared inline styles for the ReceiptModal form
const lbl: React.CSSProperties = {
  display: "block", marginBottom: 4, fontSize: 11, fontWeight: 700,
  textTransform: "uppercase", letterSpacing: "0.1em", color: "#475569",
};
const inp: React.CSSProperties = {
  width: "100%", height: 38, padding: "0 10px", border: "1px solid #cbd8e7",
  borderRadius: 8, fontSize: 13, fontFamily: "inherit", outline: "none",
  background: "#fff", color: "#1e3a5f", boxSizing: "border-box",
};
const btnPrimary: React.CSSProperties = {
  width: "100%", height: 40, background: "#0562b9", color: "#fff",
  fontWeight: 700, fontSize: 14, border: "none", borderRadius: 10, cursor: "pointer",
};
const btnSecondary: React.CSSProperties = {
  height: 40, background: "#fff", color: "#074e91",
  fontWeight: 700, fontSize: 13, border: "1.5px solid #cbd8e7",
  borderRadius: 10, cursor: "pointer",
};

function parseReceiptDate(dateStr?: string | null): { year: number; month: number; day: number } | null {
  if (!dateStr || typeof dateStr !== "string") return null;

  const str = dateStr.trim();
  if (!str) return null;

  const clean = str.split("T")[0].split(" ")[0];

  let delimiter = "";
  if (clean.includes("-")) delimiter = "-";
  else if (clean.includes("/")) delimiter = "/";

  if (delimiter) {
    const parts = clean.split(delimiter);
    if (parts.length === 3) {
      const p0 = parseInt(parts[0], 10);
      const p1 = parseInt(parts[1], 10);
      const p2 = parseInt(parts[2], 10);

      // Format: YYYY-MM-DD or YYYY/MM/DD
      if (p0 >= 1000 && !isNaN(p1) && p1 >= 1 && p1 <= 12 && !isNaN(p2)) {
        return { year: p0, month: p1, day: p2 };
      }
      // Format: DD-MM-YYYY or DD/MM/YYYY
      if (p2 >= 1000 && !isNaN(p1) && p1 >= 1 && p1 <= 12 && !isNaN(p0)) {
        return { year: p2, month: p1, day: p0 };
      }
    }
  }

  const d = new Date(str);
  if (!isNaN(d.getTime())) {
    return { year: d.getFullYear(), month: d.getMonth() + 1, day: d.getDate() };
  }

  return null;
}

function ReceiptsView({ bridge }: { bridge: HostBridge }) {
  const [receipts, setReceipts] = useState<ReceiptRecord[]>([]);

  const [search, setSearch] = useState("");
  const currYear = new Date().getFullYear();
  const [inputYear, setInputYear] = useState<number | "">(currYear);
  const [inputMonth, setInputMonth] = useState<number | "">("");

  const [appliedSearch, setAppliedSearch] = useState("");
  const [appliedYear, setAppliedYear] = useState<number | null>(null);
  const [appliedMonth, setAppliedMonth] = useState<number | null>(null);

  // Receipt Modal state
  const [receiptModal, setReceiptModal] = useState<Partial<ReceiptFormData & { payment_date?: string; student_name?: string; name?: string; remarks?: string; course?: string }> | null>(null);

  const MONTH_NAMES = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December"
  ];

  const refresh = useCallback(() => {
    bridge.getReceipts("").then(setReceipts);
  }, [bridge]);

  useEffect(() => {
    refresh();
    const timer = setInterval(() => {
      refresh();
    }, 1500);
    return () => clearInterval(timer);
  }, [refresh]);

  const handleApplyFilter = () => {
    setAppliedSearch(search.trim());
    setAppliedYear(inputYear !== "" ? Number(inputYear) : null);
    setAppliedMonth(inputMonth !== "" ? Number(inputMonth) : null);
  };

  const handleClearFilter = () => {
    setSearch("");
    setInputYear("");
    setInputMonth("");
    setAppliedSearch("");
    setAppliedYear(null);
    setAppliedMonth(null);
  };

  const filtered = receipts.filter((r) => {
    // 1. Search Query Filter (Receipt No, Student ID, Student Name, Payment Mode, Towards)
    if (appliedSearch) {
      const q = appliedSearch.toLowerCase();
      const matchNo = (r.receipt_no || "").toLowerCase().includes(q);
      const matchId = (r.student_id || "").toLowerCase().includes(q);
      const matchName = (r.student || "").toLowerCase().includes(q);
      const matchMode = (r.payment_mode || "").toLowerCase().includes(q);
      const matchTowards = (r.towards || "").toLowerCase().includes(q);

      if (!matchNo && !matchId && !matchName && !matchMode && !matchTowards) {
        return false;
      }
    }

    // 2. Year & Month Filter
    if (appliedYear !== null || appliedMonth !== null) {
      const parsed = parseReceiptDate(r.date) || parseReceiptDate(r.created_at);
      if (!parsed) return false;

      if (appliedYear !== null && parsed.year !== appliedYear) {
        return false;
      }
      if (appliedMonth !== null && parsed.month !== appliedMonth) {
        return false;
      }
    }

    return true;
  });

  return (
    <section className="p-9">
      <PageHeader
        label="Receipts"
        title="Receipt management"
        description="View, filter, generate, and print student fee receipts with live A5 preview."
        action={
          <Button primary onClick={() => bridge.launchReceiptApp("")}>
            + Open Receipt App
          </Button>
        }
      />
      <div className="mt-7 flex flex-wrap items-end gap-3">
        {/* Search Bar */}
        <div className="relative flex-1 min-w-[280px]">
          <label className="mb-1 block text-xs font-bold uppercase text-slate-600">Search Receipts</label>
          <div className="relative">
            <Search className="absolute left-3 top-3 text-slate-400" size={18} />
            <input
              type="text"
              placeholder="Search by Receipt No, Student ID, or Student Name..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter") handleApplyFilter();
              }}
              className="h-10 w-full rounded-xl border border-line bg-white pl-10 pr-4 text-sm outline-none focus:border-blue"
            />
          </div>
        </div>

        {/* Year Input */}
        <div>
          <label className="mb-1 block text-xs font-bold uppercase text-slate-600">Year</label>
          <input
            type="number"
            placeholder="All Years"
            value={inputYear}
            onChange={(e) => setInputYear(e.target.value ? Number(e.target.value) : "")}
            onKeyDown={(e) => {
              if (e.key === "Enter") handleApplyFilter();
            }}
            className="h-10 w-28 rounded-xl border border-line bg-white px-3 text-sm font-semibold outline-none focus:border-blue"
          />
        </div>

        {/* Month Dropdown */}
        <div>
          <label className="mb-1 block text-xs font-bold uppercase text-slate-600">Month</label>
          <select
            value={inputMonth}
            onChange={(e) => setInputMonth(e.target.value ? Number(e.target.value) : "")}
            className="h-10 w-48 rounded-xl border border-line bg-white px-3 text-sm font-semibold outline-none focus:border-blue"
          >
            <option value="">All Months</option>
            {MONTH_NAMES.map((name, idx) => (
              <option key={name} value={idx + 1}>
                {idx + 1} - {name}
              </option>
            ))}
          </select>
        </div>

        {/* Action Buttons */}
        <div className="flex gap-2">
          <Button primary onClick={handleApplyFilter}>
            Apply Filter
          </Button>
          {(appliedSearch || appliedYear !== null || appliedMonth !== null || search || inputYear !== "" || inputMonth !== "") && (
            <Button onClick={handleClearFilter}>
              Clear Filter
            </Button>
          )}
        </div>
      </div>
      <Card className="mt-6 p-5">
        <div className="scrollbar overflow-x-auto">
          <table className="w-full min-w-[1000px] text-left text-sm">
            <thead>
              <tr className="bg-mist text-xs font-bold uppercase tracking-wider text-slate-600">
                <th className="border-b border-line px-4 py-3">Receipt Number</th>
                <th className="border-b border-line px-4 py-3">Student ID</th>
                <th className="border-b border-line px-4 py-3">Student Name</th>
                <th className="border-b border-line px-4 py-3">Amount</th>
                <th className="border-b border-line px-4 py-3">Date</th>
                <th className="border-b border-line px-4 py-3">Payment Mode</th>
                <th className="border-b border-line px-4 py-3">Actions</th>
              </tr>
            </thead>
            <tbody>
              {filtered.length > 0 ? (
                filtered.map((r, i) => (
                  <tr key={r.id || i} className="border-b border-slate-100 hover:bg-mist/50">
                    <td className="px-4 py-3.5 font-bold text-navy">{r.receipt_no || "-"}</td>
                    <td className="px-4 py-3.5 font-semibold text-slate-700">{r.student_id || "-"}</td>
                    <td className="px-4 py-3.5 font-semibold text-slate-800">{r.student || "-"}</td>
                    <td className="px-4 py-3.5 font-bold text-blue">{money(r.amount)}</td>
                    <td className="px-4 py-3.5 text-slate-600">{r.date || "-"}</td>
                    <td className="px-4 py-3.5 text-slate-600">{r.payment_mode || "-"}</td>
                    <td className="px-4 py-3.5">
                      <div className="flex gap-2">
                        <Button onClick={() => bridge.launchReceiptApp(JSON.stringify(r))}>
                          Open App
                        </Button>
                        <Button
                          primary
                          onClick={async () => {
                            const res = await bridge.generateReceiptPdf(JSON.stringify(r));
                            if (res.ok && res.path) {
                              window.alert(`Receipt PDF generated:\n${res.path}`);
                              await bridge.openFile(res.path);
                            } else {
                              window.alert(`PDF error: ${res.error || "Failed to generate PDF"}`);
                            }
                          }}
                        >
                          Export A5 PDF
                        </Button>
                        <Button
                          onClick={async () => {
                            const res = await bridge.printReceiptPdf(JSON.stringify(r));
                            if (res.ok) {
                              window.alert("Receipt sent to printer.");
                            } else {
                              window.alert(`Print error: ${res.error || "Print failed"}`);
                            }
                          }}
                        >
                          Print
                        </Button>
                        <Button
                          danger
                          onClick={async () => {
                            const confirmed = window.confirm("Are you sure you want to delete this receipt?");
                            if (!confirmed) return;
                            if (!r.id) {
                              window.alert("Cannot delete receipt: missing receipt ID.");
                              return;
                            }
                            try {
                              const res = await bridge.deleteReceipt(r.id);
                              if (res.ok) {
                                refresh();
                              } else {
                                window.alert(`Failed to delete receipt: ${res.error || "Unknown error"}`);
                              }
                            } catch (err) {
                              window.alert(`Error deleting receipt: ${err instanceof Error ? err.message : String(err)}`);
                            }
                          }}
                        >
                          Delete
                        </Button>
                      </div>
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan={7} className="px-4 py-8 text-center text-slate-500">
                    No receipt records found.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </Card>

      {/* React Receipt Modal */}
      {receiptModal !== null && (
        <ReceiptModal
          bridge={bridge}
          initialData={receiptModal}
          onClose={() => setReceiptModal(null)}
          onSaved={() => { refresh(); }}
        />
      )}
    </section>
  );
}


function Placement({ bridge }: { bridge: HostBridge }) {
  const [data, setData] = useState<any>({ records: [] });
  useLoad(() => bridge.getPlacements("{}"), [bridge], setData);
  return (
    <section className="p-9">
      <PageHeader
        label="Careers"
        title="Placement management"
        description="Only Joined = Yes and actual joined dates count."
      />
      <div className="mt-7 grid grid-cols-3 gap-4">
        <Metric
          label="Joined students"
          value={String(data.total_joined || 0)}
        />
        <Metric label="Companies" value={String(data.total_companies || 0)} />
        <Metric label="Average salary" value={money(data.avg_salary)} />
      </div>
      <Card className="mt-7 p-5">
        {(data.records || []).map((r: any, i: number) => (
          <div
            key={i}
            className="grid grid-cols-6 gap-3 border-b border-slate-100 bg-mist p-4 text-sm"
          >
            <span>{r.student_id}</span>
            <span className="font-semibold">{r.student_name}</span>
            <span>{r.company_name}</span>
            <span>{r.position}</span>
            <span>{r.salary}</span>
            <span>{r.joined_date}</span>
          </div>
        ))}
      </Card>
    </section>
  );
}
function Certificates({
  bridge,
  students,
  refreshStudents,
}: {
  bridge: HostBridge;
  students: Student[];
  refreshStudents: () => void;
}) {
  const [searchQuery, setSearchQuery] = useState("");
  const [issuedFilter, setIssuedFilter] = useState("All");
  const [courseFilter, setCourseFilter] = useState("All");
  const [dateFilter, setDateFilter] = useState("");
  const [certFilesMap, setCertFilesMap] = useState<Record<string, StoredFile[]>>({});

  const refreshCerts = useCallback(() => {
    if (!bridge || !students.length) return;
    Promise.all(
      students.map(async (s) => {
        const files = await bridge.listCertificates(s.student_id);
        return [s.student_id, files] as const;
      }),
    ).then((entries) => {
      setCertFilesMap(Object.fromEntries(entries));
    });
  }, [bridge, students]);

  useEffect(() => {
    refreshCerts();
  }, [refreshCerts]);

  const clearFilters = () => {
    setSearchQuery("");
    setIssuedFilter("All");
    setCourseFilter("All");
    setDateFilter("");
  };

  const filteredStudents = students.filter((s) => {
    const q = searchQuery.toLowerCase().trim();
    if (q) {
      const matchId = (s.student_id || "").toLowerCase().includes(q);
      const matchName = (s.name || "").toLowerCase().includes(q);
      const matchCourse = (s.course_preferred || "").toLowerCase().includes(q);
      const matchCertNo = (s.cert_no || "").toLowerCase().includes(q);
      if (!matchId && !matchName && !matchCourse && !matchCertNo) return false;
    }

    if (issuedFilter === "Yes" && s.cert_issued !== "Yes") return false;
    if (issuedFilter === "No" && s.cert_issued === "Yes") return false;

    if (courseFilter !== "All" && s.course_preferred !== courseFilter) return false;

    if (dateFilter.trim()) {
      const d = dateFilter.toLowerCase().trim();
      const matchCertDate = (s.cert_date || "").toLowerCase().includes(d);
      if (!matchCertDate) return false;
    }

    return true;
  });

  const uploadForStudent = async (studentId: string) => {
    const success = await bridge.uploadCertificate(studentId);
    if (success) {
      refreshCerts();
      refreshStudents();
    }
  };

  const replaceForStudent = async (studentId: string, index: number) => {
    const success = await bridge.replaceCertificate(studentId, index);
    if (success) {
      refreshCerts();
      refreshStudents();
    }
  };

  const removeForStudent = async (studentId: string, index: number) => {
    const success = await bridge.removeCertificate(studentId, index);
    if (success) {
      refreshCerts();
      refreshStudents();
    }
  };

  return (
    <section className="p-9">
      <PageHeader
        label="Credentials"
        title="Certificates management"
        description="Search, filter, and manage student certificate records and multi-copy certificate files."
      />

      <div className="mt-7 rounded-2xl border border-line bg-white p-5 shadow-soft space-y-4">
        <div className="flex flex-wrap items-end gap-3">
          <div className="relative min-w-[280px] flex-1">
            <span className="mb-1.5 block text-xs font-bold uppercase tracking-wider text-slate-500">
              Search Certificates
            </span>
            <div className="relative">
              <Search
                className="absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400"
                size={18}
              />
              <input
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Search by Student ID, Name, Course, or Certificate No..."
                className="h-10 w-full rounded-lg border border-line bg-mist pl-10 pr-3 text-sm outline-none focus:border-blue focus:bg-white"
              />
            </div>
          </div>
          <div className="w-44">
            <Field
              label="Issued Status"
              value={issuedFilter}
              options={["All", "Yes", "No"]}
              onChange={setIssuedFilter}
            />
          </div>
          <div className="w-52">
            <Field
              label="Course Filter"
              value={courseFilter}
              options={["All", ...COURSE_PREFERRED_OPTIONS]}
              onChange={setCourseFilter}
            />
          </div>
          <div className="w-44">
            <Field
              label="Issue Date"
              type="date"
              value={dateFilter}
              onChange={setDateFilter}
            />
          </div>
          <button
            onClick={clearFilters}
            className="h-10 rounded-lg border border-line px-4 text-xs font-bold text-slate-600 hover:border-blue hover:text-blue"
          >
            Clear Filters
          </button>
        </div>
      </div>

      <Card className="mt-6 p-5">
        <div className="flex justify-between items-center mb-4">
          <h2 className="text-lg font-bold text-navy">
            Student Certificate Records ({filteredStudents.length})
          </h2>
        </div>
        <div className="scrollbar overflow-x-auto">
          <table className="w-full min-w-[1200px] text-left text-sm">
            <thead>
              <tr className="bg-mist text-xs font-bold uppercase tracking-wider text-slate-600">
                <th className="border-b border-line px-4 py-3">#</th>
                <th className="border-b border-line px-4 py-3">Student ID</th>
                <th className="border-b border-line px-4 py-3">Student Name</th>
                <th className="border-b border-line px-4 py-3">Course</th>
                <th className="border-b border-line px-4 py-3">Issued Status</th>
                <th className="border-b border-line px-4 py-3">Issue Date</th>
                <th className="border-b border-line px-4 py-3">Certificate No</th>
                <th className="border-b border-line px-4 py-3 min-w-[420px]">Certificate Copy / Files</th>
              </tr>
            </thead>
            <tbody>
              {filteredStudents.length > 0 ? (
                filteredStudents.map((s, idx) => {
                  const certFiles = certFilesMap[s.student_id] || [];
                  return (
                    <tr key={s.student_id} className="border-b border-slate-100 hover:bg-blue-50/40">
                      <td className="px-4 py-4 text-slate-500 font-medium">{idx + 1}</td>
                      <td className="px-4 py-4 font-bold text-navy">{s.student_id}</td>
                      <td className="px-4 py-4 font-semibold text-slate-800">{s.name || "Unnamed student"}</td>
                      <td className="px-4 py-4 text-slate-600">{s.course_preferred || "-"}</td>
                      <td className="px-4 py-4">
                        <span
                          className={`inline-block rounded-md px-2.5 py-1 text-xs font-bold ${
                            s.cert_issued === "Yes"
                              ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                              : "bg-slate-100 text-slate-600"
                          }`}
                        >
                          {s.cert_issued === "Yes" ? "Issued" : "Not Issued"}
                        </span>
                      </td>
                      <td className="px-4 py-4 text-slate-600">{s.cert_date || "-"}</td>
                      <td className="px-4 py-4 font-mono text-xs font-semibold text-slate-700">
                        {s.cert_no || "-"}
                      </td>
                      <td className="px-4 py-4 min-w-[420px]">
                        <div className="space-y-2">
                          {certFiles.length > 0 ? (
                            certFiles.map((file, fileIdx) => (
                              <div
                                key={`${file.path}-${fileIdx}`}
                                className="flex flex-wrap items-center gap-2 rounded-lg bg-mist p-2 text-xs"
                              >
                                <span className="font-medium text-slate-700 truncate max-w-[180px]" title={file.path}>
                                  {file.name}
                                </span>
                                {!file.exists && (
                                  <span className="rounded bg-red-100 px-1.5 py-0.5 font-bold text-red-600">
                                    File Missing
                                  </span>
                                )}
                                <div className="ml-auto flex gap-1">
                                  <button
                                    onClick={() => bridge.openFile(file.path)}
                                    className="rounded border border-line bg-white px-2 py-1 font-bold text-slate-600 hover:border-blue hover:text-blue"
                                  >
                                    Open
                                  </button>
                                  <button
                                    onClick={() => bridge.openFolder(file.path)}
                                    className="rounded border border-line bg-white px-2 py-1 font-bold text-slate-600 hover:border-blue hover:text-blue"
                                  >
                                    Folder
                                  </button>
                                  <button
                                    onClick={() => replaceForStudent(s.student_id, fileIdx)}
                                    className="rounded border border-line bg-white px-2 py-1 font-bold text-slate-600 hover:border-blue hover:text-blue"
                                  >
                                    Replace
                                  </button>
                                  <button
                                    onClick={() => removeForStudent(s.student_id, fileIdx)}
                                    className="rounded bg-red-50 px-2 py-1 font-bold text-red-600 hover:bg-red-600 hover:text-white"
                                  >
                                    Remove
                                  </button>
                                </div>
                              </div>
                            ))
                          ) : (
                            <span className="text-xs text-slate-400 italic">No certificate uploaded</span>
                          )}
                          <div>
                            <button
                              onClick={() => uploadForStudent(s.student_id)}
                              className="mt-1 rounded-lg border border-blue bg-blue-50/50 px-3 py-1.5 text-xs font-bold text-blue hover:bg-blue hover:text-white"
                            >
                              + Upload Certificate
                            </button>
                          </div>
                        </div>
                      </td>
                    </tr>
                  );
                })
              ) : (
                <tr>
                  <td colSpan={8} className="px-4 py-8 text-center text-slate-500">
                    No certificate records match the specified search and filter criteria.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </Card>
    </section>
  );
}
function Reports({ bridge }: { bridge: HostBridge }) {
  const [data, setData] = useState<any>({});
  const year = new Date().getFullYear();
  useLoad(() => bridge.getAnnualReports(year), [bridge, year], setData);
  const render = (
    title: string,
    headers: string[],
    rows: any[],
    fields: string[],
  ) => (
    <Card className="p-5">
      <h2 className="font-bold text-navy">{title}</h2>
      <table className="mt-4 w-full text-left text-sm">
        <thead>
          <tr className="bg-mist text-xs uppercase text-slate-500">
            {headers.map((h) => (
              <th key={h} className="px-4 py-3">
                {h}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows?.map((row: any, i: number) => (
            <tr key={i} className="border-b border-slate-100">
              {fields.map((f) => (
                <td key={f} className="px-4 py-3">
                  {row[f] ?? 0}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </Card>
  );
  return (
    <section className="p-9">
      <PageHeader
        label="Analytics"
        title="Reports & analytics"
        description={`January through December ${year}, sourced from Python calculations.`}
      />
      <div className="mt-7 space-y-5">
        {render(
          "Monthly fee collection",
          [
            "Month",
            "Total Fees Collected",
            "Students Paid",
            "Number of Payments",
          ],
          data.fees?.months,
          ["month", "total_collection", "students_paid", "num_payments"],
        )}
        {render(
          "Monthly students joined",
          ["Month", "New Students Registered"],
          data.students?.months,
          ["month", "students_registered"],
        )}
        {render(
          "Monthly placements",
          ["Month", "Placements"],
          data.placements?.months,
          ["month", "students_joined"],
        )}
      </div>
    </section>
  );
}
function SettingsPage({ bridge }: { bridge: HostBridge }) {
  const [settings, setSettings] = useState<Record<string, string>>({});
  useLoad(() => bridge.getSettings(), [bridge], setSettings);
  return (
    <section className="p-9">
      <PageHeader
        label="Configuration"
        title="Settings"
        description="Institute identity and persistent storage."
      />
      <Card className="mt-7 grid grid-cols-2 gap-5 p-6">
        {Object.entries(settings).map(([key, value]) => (
          <Field key={key} label={key.split("_").join(" ")} value={value} />
        ))}
        <Button primary onClick={() => bridge.openDataFolder()}>
          Open StudentData folder
        </Button>
      </Card>
    </section>
  );
}
function Backups({ bridge }: { bridge: HostBridge }) {
  const [message, setMessage] = useState("");
  return (
    <section className="p-9">
      <PageHeader
        label="Safety"
        title="Backup & restore"
        description="Full StudentData archives with safety backup before restore."
      />
      <div className="mt-7 grid grid-cols-2 gap-5">
        <Card className="p-6">
          <h2 className="text-lg font-bold text-navy">Create full backup</h2>
          <p className="mt-2 text-sm text-slate-500">
            Creates a timestamped ZIP containing database.sqlite and all uploaded documents/photos.
          </p>
          <div className="mt-5">
            <Button
              primary
              onClick={() =>
                bridge.createBackup().then((path) =>
                  setMessage(`Backup created: ${path}`),
                )
              }
            >
              Create Backup Archive
            </Button>
          </div>
        </Card>
        <Card className="p-6">
          <h2 className="text-lg font-bold text-navy">Restore from backup</h2>
          <p className="mt-2 text-sm text-slate-500">
            Select a previously created ZIP backup archive to restore.
          </p>
          <div className="mt-5">
            <Button
              onClick={() =>
                bridge.restoreBackup().then((res) =>
                  setMessage(res ? "Restore complete." : "Restore cancelled or failed."),
                )
              }
            >
              Restore Archive...
            </Button>
          </div>
        </Card>
      </div>
      {message && (
        <Card className="mt-5 p-4 text-sm font-semibold text-blue">
          {message}
        </Card>
      )}
    </section>
  );
}
