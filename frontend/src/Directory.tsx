import { Search } from "lucide-react";
import type { HostBridge, Student } from "./bridge";

type Props = {
  bridge: HostBridge;
  students: Student[];
  query: string;
  setQuery: (value: string) => void;
  open: (studentId: string) => void;
  newStudent: () => void;
  refresh: () => void;
};

const money = (value = 0) =>
  `₹ ${Math.max(0, Number(value || 0)).toLocaleString("en-IN", { minimumFractionDigits: 2 })}`;

export default function Directory({
  bridge,
  students,
  query,
  setQuery,
  open,
  newStudent,
  refresh,
}: Props) {
  const remove = async (student: Student) => {
    const confirmed = window.confirm(
      `Delete Student?\n\nStudent Name: ${student.name || "Unnamed student"}\nStudent ID: ${student.student_id}\n\nThis will permanently delete this student's complete record and associated data.`,
    );
    if (!confirmed) return;
    if (await bridge.deleteStudent(student.student_id)) refresh();
  };

  const handlePdf = async (studentId: string) => {
    try {
      const res = await bridge.generateStudentPdf(studentId);
      const pdfRes =
        typeof res === "string" ? { ok: Boolean(res), path: res } : (res as any);

      if (pdfRes?.ok && pdfRes?.path) {
        window.alert(`PDF generated successfully.\nFile location:\n${pdfRes.path}`);
        await bridge.openFile(pdfRes.path);
      } else {
        window.alert(
          `PDF generation failed: ${pdfRes?.error || "Student record could not be found or generated."}`,
        );
      }
    } catch (err) {
      window.alert(
        `PDF error: ${err instanceof Error ? err.message : String(err)}`,
      );
    }
  };

  const handlePrint = async (studentId: string) => {
    try {
      const res = await bridge.printStudent(studentId);
      const printRes =
        typeof res === "string" ? { ok: Boolean(res) } : (res as any);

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
  };

  return (
    <section className="p-9">
      <div className="flex items-end justify-between">
        <div>
          <p className="text-xs font-bold uppercase tracking-[.18em] text-blue">
            Records
          </p>
          <h1 className="mt-2 text-3xl font-bold tracking-tight text-navy">
            Student directory
          </h1>
          <p className="mt-2 text-sm text-slate-500">
            Search, review, and manage every student record.
          </p>
        </div>
        <button
          onClick={newStudent}
          className="rounded-xl bg-blue px-4 py-2.5 text-sm font-bold text-white hover:bg-[#265fa5]"
        >
          + Register new student
        </button>
      </div>
      <div className="mt-7 rounded-2xl border border-line bg-white p-4 shadow-soft">
        <div className="flex gap-3">
          <div className="relative min-w-0 flex-1">
            <Search
              className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-400"
              size={18}
            />
            <input
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              placeholder="Search by ID, name, mobile, course, or company"
              className="h-12 w-full rounded-xl border border-line bg-mist pl-11 pr-4 text-sm outline-none focus:border-blue focus:bg-white"
            />
          </div>
          <button
            onClick={() => setQuery("")}
            className="rounded-xl border border-line px-4 text-sm font-bold text-slate-600"
          >
            Clear search
          </button>
        </div>
        <div className="scrollbar mt-5 overflow-x-auto">
          <table className="w-full min-w-[1400px] text-left text-sm">
            <thead>
              <tr className="bg-mist text-[11px] uppercase tracking-wider text-slate-500">
                {[
                  "#",
                  "Student ID",
                  "Student Name",
                  "Mobile",
                  "Course",
                  "Admission Date",
                  "Total Fees",
                  "Paid",
                  "Balance Fees",
                  "Actions",
                ].map((header) => (
                  <th
                    key={header}
                    className={`border-b border-line px-4 py-4 ${header === "Student Name" ? "min-w-[300px]" : ""}`}
                  >
                    {header}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {students.map((student, index) => (
                <tr key={student.student_id} className="hover:bg-blue-50/40">
                  <td className="border-b border-slate-100 px-4 py-4 text-slate-500">
                    {index + 1}
                  </td>
                  <td className="border-b border-slate-100 px-4 py-4 font-semibold">
                    {student.student_id}
                  </td>
                  <td
                    className="min-w-[300px] border-b border-slate-100 px-4 py-4 font-semibold"
                    title={student.name}
                  >
                    {student.name || "Unnamed student"}
                  </td>
                  <td className="border-b border-slate-100 px-4 py-4">
                    {student.mobile || "-"}
                  </td>
                  <td className="border-b border-slate-100 px-4 py-4">
                    {student.course_preferred || "-"}
                  </td>
                  <td className="border-b border-slate-100 px-4 py-4">
                    {student.app_date ||
                      student.created_at?.slice(0, 10) ||
                      "-"}
                  </td>
                  <td className="border-b border-slate-100 px-4 py-4">
                    {money(student.total_fee)}
                  </td>
                  <td className="border-b border-slate-100 px-4 py-4">
                    {money(student.paid_amount)}
                  </td>
                  <td className="border-b border-slate-100 px-4 py-4 font-semibold text-amber-700">
                    {money(student.balance_amount)}
                  </td>
                  <td className="border-b border-slate-100 px-4 py-4">
                    <div className="flex gap-2">
                      <button
                        onClick={() => open(student.student_id)}
                        className="rounded-lg border border-line px-3 py-2 text-xs font-bold text-blue"
                      >
                        View Profile
                      </button>
                      <button
                        onClick={() => handlePdf(student.student_id)}
                        className="rounded-lg border border-line px-3 py-2 text-xs font-bold text-slate-600"
                      >
                        PDF
                      </button>
                      <button
                        onClick={() => handlePrint(student.student_id)}
                        className="rounded-lg border border-line px-3 py-2 text-xs font-bold text-slate-600"
                      >
                        Print
                      </button>
                      <button
                        onClick={() => remove(student)}
                        className="rounded-lg bg-red-50 px-3 py-2 text-xs font-bold text-red-700 hover:bg-red-600 hover:text-white"
                      >
                        Delete
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </section>
  );
}
