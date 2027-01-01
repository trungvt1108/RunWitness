package main

import (
	"context"
	"github.com/trungvt1108/RunWitness/internal/cli"
	"github.com/trungvt1108/RunWitness/internal/collector"
	"os"
	"os/signal"
)

func main() {
	ctx, cancel := signal.NotifyContext(context.Background(), os.Interrupt)
	code := cli.Run(ctx, os.Args[1:], os.Stdout, os.Stderr, collector.Collect)
	cancel()
	os.Exit(code)
}
