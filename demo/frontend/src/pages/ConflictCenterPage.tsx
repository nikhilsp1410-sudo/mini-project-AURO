import { useState } from "react";
import { api } from "@/services/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { ShieldAlert, AlertTriangle } from "lucide-react";

export default function ConflictCenterPage() {
  const [scheduleId, setScheduleId] = useState("1");
  const [conflicts, setConflicts] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

  const loadConflicts = async () => {
    setLoading(true);
    try {
      const res = await api.getScheduleConflicts(scheduleId);
      setConflicts(res || []);
    } catch (err: any) {
      setConflicts([]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Conflict Center</h1>
        <p className="text-slate-600">Detect and review scheduling conflicts across resources.</p>
      </div>

      <Card className="bg-white border max-w-lg">
        <CardHeader>
          <CardTitle>Run Conflict Detection</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            <label className="text-sm font-medium text-slate-700">Schedule Version</label>
            <input
              className="border rounded px-3 py-2 w-full"
              value={scheduleId}
              onChange={(e) => setScheduleId(e.target.value)}
            />
            <button
              onClick={loadConflicts}
              disabled={loading}
              className="w-full bg-blue-600 text-white py-2 rounded hover:bg-blue-700 disabled:opacity-60 flex items-center justify-center gap-2"
            >
              {loading ? <AlertTriangle className="h-4 w-4 animate-spin" /> : <ShieldAlert className="h-4 w-4" />}
              Detect Conflicts
            </button>
          </div>
        </CardContent>
      </Card>

      <Card className="bg-white border">
        <CardHeader>
          <CardTitle>Detected Conflicts</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Type</TableHead>
                  <TableHead>Assignment</TableHead>
                  <TableHead>Conflicting Assignment</TableHead>
                  <TableHead>Resource</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {conflicts.length === 0 ? (
                  <TableRow>
                    <TableCell colSpan={4} className="text-center text-slate-400 py-4">
                      No conflicts detected
                    </TableCell>
                  </TableRow>
                ) : (
                  conflicts.map((c, i) => (
                    <TableRow key={i}>
                      <TableCell className="text-red-600 text-sm font-medium">{c.type || "room"}</TableCell>
                      <TableCell className="text-sm">{c.assignment_id}</TableCell>
                      <TableCell className="text-sm">{c.conflicting_assignment_id || "—"}</TableCell>
                      <TableCell className="text-sm">{c.room_id || "—"}</TableCell>
                    </TableRow>
                  ))
                )}
              </TableBody>
            </Table>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}