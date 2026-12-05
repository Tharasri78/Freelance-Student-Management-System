export type Student = {
  student_id: string;
  name?: string;
  mobile?: string;
  course_preferred?: string;
  app_date?: string;
  created_at?: string;
  total_fee?: number;
  paid_amount?: number;
  balance_amount?: number;
  cert_issued?: string;
  cert_date?: string;
  cert_no?: string;
  father_name?: string;
  sex?: string;
  dob?: string;
  email?: string;
  education?: string;
  branch_preferred?: string;
  batch_preferred?: string;
  hostel_facility?: string;
  payment_preference?: string;
  address?: string;
  photo_path?: string;
  status?: string;
  course_start_date?: string;
  course_end_date?: string;
  payments?: Payment[];
  placements?: Record<string, Placement>;
  hostel?: Record<string, unknown>;
  review?: Record<string, unknown>;
  documents?: Record<string, string[]>;
  certificate_files?: string[];
};

export type Payment = {
  payment_date?: string;
  amount?: number;
  payment_mode?: string;
  receipt_no?: string;
  remarks?: string;
};
export type Placement = {
  interview_attended?: string;
  interview_date?: string;
  company_name?: string;
  interview_result?: string;
  joined?: string;
  joined_date?: string;
  salary?: string;
  position?: string;
  agreement_path?: string;
};

export type StoredFile = { path: string; name: string; exists: boolean };
export type SaveStudentResult = {
  ok: boolean;
  student_id?: string;
  error?: string;
};
export type PdfResult = {
  ok: boolean;
  path?: string;
  printed?: boolean;
  error?: string;
};

export type ReceiptRecord = {
  id?: number;
  receipt_no?: string;
  date?: string;
  student_id?: string;
  student?: string;
  amount?: number;
  amount_words?: string;
  towards?: string;
  payment_mode?: string;
  created_at?: string;
};

export type HostBridge = {
  listStudents(search: string): Promise<Student[]>;
  getDashboardStats(): Promise<Record<string, any>>;
  getStudent(studentId: string): Promise<Student | null>;
  listDocuments(studentId: string): Promise<Record<string, StoredFile[]>>;
  listCertificates(studentId: string): Promise<StoredFile[]>;
  uploadDocument(studentId: string, category: string): Promise<boolean>;
  replaceDocument(
    studentId: string,
    category: string,
    index: number,
  ): Promise<boolean>;
  removeDocument(
    studentId: string,
    category: string,
    index: number,
  ): Promise<boolean>;
  uploadCertificate(studentId: string): Promise<boolean>;
  replaceCertificate(studentId: string, index: number): Promise<boolean>;
  removeCertificate(studentId: string, index: number): Promise<boolean>;
  openFile(path: string): Promise<boolean>;
  openFolder(path: string): Promise<boolean>;
  newStudentId(): Promise<string>;
  saveStudent(payload: string): Promise<SaveStudentResult>;
  addPayment(
    studentId: string,
    date: string,
    amount: number,
    mode: string,
    receipt: string,
    remarks: string,
  ): Promise<number>;
  getPayments(studentId: string): Promise<Payment[]>;
  getMonthlyFeeReport(
    year: number,
    month: number,
  ): Promise<Record<string, any>>;
  getAnnualReports(year: number): Promise<Record<string, any>>;
  getPlacements(filters: string): Promise<Record<string, any>>;
  getSettings(): Promise<Record<string, string>>;
  createBackup(): Promise<string>;
  restoreBackup(): Promise<any>;
  generateStudentPdf(studentId: string): Promise<PdfResult | string>;
  printStudent(studentId: string): Promise<PdfResult | boolean>;
  openDataFolder(): Promise<boolean>;
  deleteStudent(studentId: string): Promise<boolean>;
  uploadPhoto(studentId: string): Promise<string>;
  getLogoPath(): Promise<string>;
  launchReceiptApp(payload?: string): Promise<boolean>;
  getReceipts(search?: string): Promise<ReceiptRecord[]>;
  saveReceiptRecord(payload: string): Promise<{ ok: boolean; id?: number; error?: string }>;
  getNextReceiptNo(): Promise<string>;
  generateReceiptPdf(payloadOrIdentifier: string): Promise<PdfResult>;
  printReceiptPdf(payloadOrIdentifier: string): Promise<PdfResult>;
  deleteReceipt(receiptId: number): Promise<{ ok: boolean; error?: string }>;
};

type RawBridge = Record<
  string,
  (...args: [...unknown[], (result: string) => void]) => void
>;
type QtChannel = { objects: { bridge: RawBridge } };
type QtWebChannel = new (
  transport: unknown,
  callback: (channel: QtChannel) => void,
) => void;

declare global {
  interface Window {
    qt?: { webChannelTransport: unknown };
    QWebChannel?: QtWebChannel;
  }
}

const fallback: HostBridge = {
  async listStudents() {
    return [];
  },
  async getDashboardStats() {
    return {};
  },
  async getStudent() {
    return null;
  },
  async listDocuments() {
    return {};
  },
  async listCertificates() {
    return [];
  },
  async uploadDocument() {
    return false;
  },
  async replaceDocument() {
    return false;
  },
  async removeDocument() {
    return false;
  },
  async uploadCertificate() {
    return false;
  },
  async replaceCertificate() {
    return false;
  },
  async removeCertificate() {
    return false;
  },
  async openFile() {
    return false;
  },
  async openFolder() {
    return false;
  },
  async newStudentId() {
    return "";
  },
  async saveStudent() {
    return { ok: false, error: "Bridge is not connected." };
  },
  async addPayment() {
    return 0;
  },
  async getPayments() {
    return [];
  },
  async getMonthlyFeeReport() {
    return {};
  },
  async getAnnualReports() {
    return {};
  },
  async getPlacements() {
    return {};
  },
  async getSettings() {
    return {};
  },
  async createBackup() {
    return "";
  },
  async restoreBackup() {
    return false;
  },
  async generateStudentPdf() {
    return { ok: false, error: "Bridge is not connected." };
  },
  async printStudent() {
    return { ok: false, error: "Bridge is not connected." };
  },
  async openDataFolder() {
    return false;
  },
  async deleteStudent() {
    return false;
  },
  async uploadPhoto() {
    return "";
  },
  async getLogoPath() {
    return "";
  },
  async launchReceiptApp() {
    return false;
  },
  async getReceipts() {
    return [];
  },
  async saveReceiptRecord() {
    return { ok: false, error: "Bridge is not connected." };
  },
  async getNextReceiptNo() {
    return "NPC/26-27/1001";
  },
  async generateReceiptPdf() {
    return { ok: false, error: "Bridge is not connected." };
  },
  async printReceiptPdf() {
    return { ok: false, error: "Bridge is not connected." };
  },
  async deleteReceipt() {
    return { ok: false, error: "Bridge is not connected." };
  },
};

export async function createBridge(): Promise<HostBridge> {
  if (!window.qt?.webChannelTransport || !window.QWebChannel) return fallback;
  return new Promise((resolve) => {
    new window.QWebChannel!(window.qt!.webChannelTransport, (channel) => {
      const raw = channel.objects.bridge;
      const call = (name: string, ...args: unknown[]) =>
        new Promise<any>((done) =>
          raw[name](...args, (result) => done(JSON.parse(result))),
        );
      resolve({
        listStudents: (search) => call("listStudents", search),
        getDashboardStats: () => call("getDashboardStats"),
        getStudent: (studentId) => call("getStudent", studentId),
        listDocuments: (studentId) => call("listDocuments", studentId),
        listCertificates: (studentId) => call("listCertificates", studentId),
        uploadDocument: (studentId, category) =>
          call("uploadDocument", studentId, category),
        replaceDocument: (studentId, category, index) =>
          call("replaceDocument", studentId, category, index),
        removeDocument: (studentId, category, index) =>
          call("removeDocument", studentId, category, index),
        uploadCertificate: (studentId) => call("uploadCertificate", studentId),
        replaceCertificate: (studentId, index) =>
          call("replaceCertificate", studentId, index),
        removeCertificate: (studentId, index) =>
          call("removeCertificate", studentId, index),
        openFile: (path) => call("openFile", path),
        openFolder: (path) => call("openFolder", path),
        newStudentId: () => call("newStudentId"),
        saveStudent: (payload) => call("saveStudent", payload),
        addPayment: (studentId, date, amount, mode, receipt, remarks) =>
          call("addPayment", studentId, date, amount, mode, receipt, remarks),
        getPayments: (studentId) => call("getPayments", studentId),
        getMonthlyFeeReport: (year, month) =>
          call("getMonthlyFeeReport", year, month),
        getAnnualReports: (year) => call("getAnnualReports", year),
        getPlacements: (filters) => call("getPlacements", filters),
        getSettings: () => call("getSettings"),
        createBackup: () => call("createBackup"),
        restoreBackup: () => call("restoreBackup"),
        generateStudentPdf: (studentId) =>
          call("generateStudentPdf", studentId),
        printStudent: (studentId) => call("printStudent", studentId),
        openDataFolder: () => call("openDataFolder"),
        deleteStudent: (studentId) => call("deleteStudent", studentId),
        uploadPhoto: (studentId) => call("uploadPhoto", studentId),
        getLogoPath: () => call("getLogoPath"),
        launchReceiptApp: (payload) => call("launchReceiptApp", payload || ""),
        getReceipts: (search) => call("getReceipts", search || ""),
        saveReceiptRecord: (payload) => call("saveReceiptRecord", payload),
        getNextReceiptNo: () => call("getNextReceiptNo"),
        generateReceiptPdf: (payloadOrIdentifier) => call("generateReceiptPdf", payloadOrIdentifier),
        printReceiptPdf: (payloadOrIdentifier) => call("printReceiptPdf", payloadOrIdentifier),
        deleteReceipt: (receiptId) => call("deleteReceipt", receiptId),
      });
    });
  });
}
