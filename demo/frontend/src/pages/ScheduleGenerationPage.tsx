import { useState } from "react";
import { api } from "@/services/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { RotateCw, Loader2 } from "lucide-react";

export default function ScheduleGenerationPage() {
  const [dept, setDept] = useState("");
  const [year, setYear] = useState("");
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const handleGenerate = async () => {
    setLoading(true);
    try {
      const res = await api.generateSchedule({ department_id: dept || undefined, year: year || undefined });
      setResult(res);
    } catch (err: any) {
      alert(err.response?.data?.detail || "Generation failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Schedule Generation</h1>
        <p className="text-slate-600">Generate initial academic timetables for departments and semesters.</p>
      </div>

      <Card className="bg-white border max-w-2xl">
        <CardHeader>
          <CardTitle>Generate New Timetable</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Department</label>
              <select
                className="w-full border rounded px-3 py-2"
                value={dept}
                onChange={(e) => setDept(e.target.value)}
              >
                <option value="">Select Department</option>
                <option value="CSE">CSE</option>
                <option value="ECE">ECE</option>
                <option value="MECH">MECH</option>
                <option value="CIVIL">CIVIL</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Year / Semester</label>
              <select
                className="w-full border rounded px-3 py-2"
                value={year}
                onChange={(e) => setYear(e.target.value)}
              >
                <option value="">Select Year</option>
                <option value="Y1">Year 1 (Sem I)</option>
                <option value="Y2">Year 2 (Sem III)</option>
                <option value="Y3">Year 3 (Sem V)</option>
                <option value="Y4">Year 4 (Sem VII)</option>
              </select>
            </div>
          </div>

          <div className="pt-4">
            <Button onClick={handleGenerate} disabled={loading} className="w-full bg-blue-600 text-white py-2 hover:bg-blue-700">
              {loading ? <Loader2 className="h-4 w-4 animate-spin mr-2" /> : <RotateCw className="h-4 w-4 mr-2" />}
              Generate Timetable
            </Button>
          </div>
        </CardContent>
      </Card>

      {result && (
        <Card className="bg-white border max-w-2xl">
          <CardHeader>
            <CardTitle>Generation Result</CardTitle>
          </CardHeader>
          <CardContent>
            <pre className="bg-slate-100 p-3 rounded text-xs overflow-x-auto">{JSON.stringify(result, null, 2)}</pre>
          </CardContent>
        </Card>
      )}
    </div>
  );
}