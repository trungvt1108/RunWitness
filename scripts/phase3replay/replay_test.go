package main

import (
	"compress/gzip"
	"encoding/json"
	"os"
	"strings"
	"testing"

	"github.com/trungvt1108/RunWitness/incidents"
	"github.com/trungvt1108/RunWitness/internal/analysis"
	"github.com/trungvt1108/RunWitness/internal/parser"
)

// Replay the original independent adjudications. Family and case keys are
// intentionally not decoded. This checks both directions of overstatement.
func TestHistoricalEvidenceContract(t *testing.T) {
	file, err := os.Open("../../benchmarks/phase2/independent/cases.jsonl.gz")
	if err != nil {
		t.Fatal(err)
	}
	defer func() {
		if e := file.Close(); e != nil {
			t.Error(e)
		}
	}()
	stream, err := gzip.NewReader(file)
	if err != nil {
		t.Fatal(err)
	}
	defer func() {
		if e := stream.Close(); e != nil {
			t.Error(e)
		}
	}()
	dec := json.NewDecoder(stream)
	var total, held, recovered, withheld int
	for dec.More() {
		var row struct {
			Data     json.RawMessage
			Incident incidents.Pack
			Decision string
		}
		if err = dec.Decode(&row); err != nil {
			t.Fatal(err)
		}
		src, err := parser.Import(row.Data)
		if err != nil {
			t.Fatal(err)
		}
		report := analysis.Analyze(src, row.Incident)
		got := strings.ToLower(report.Decision)
		if got != row.Decision && got != "abstain" {
			t.Fatalf("row %d: claimed %s where evidence supports %s", total, got, row.Decision)
		}
		switch row.Decision {
		case "abstain":
			held++
		case "positive":
			if got == "positive" {
				recovered++
			}
		case "negative":
			if got == "abstain" {
				withheld++
			}
		default:
			t.Fatal("oracle state")
		}
		total++
	}
	if total != 1728 || held != 984 || recovered != 0 {
		t.Fatalf("changed population or source trust policy %d/%d/%d/%d", total, held, recovered, withheld)
	}
}
