#!/bin/bash
set -e

if ! krak2 --version
then
	echo "krak2 not found, downloading from GitHub..."
	if [ -z $TMPDIR ]
	then
		export TMPDIR="/tmp"
	fi

	rm -rf $TMPDIR/pjvm-ci/*
	mkdir -p $TMPDIR/pjvm-ci
	pushd $TMPDIR/pjvm-ci

	gh run -R Storyyeller/Krakatau download 46990476329 -n "artifact-x86_64-unknown-linux-musl"
	tar zxf *.tar.gz

	if [ `uname -m` != x86_64 ]
	then
		echo "Current machine is not x86_64, setting up QEMU wrapper"
		qemu-x86_64 -version
		mv krak2 krak2-original
		cat > krak2 << EOF
#!/bin/bash
exec qemu-x86_64 "\$(dirname "\$0")/krak2-original" \$@
EOF
		chmod +x krak2
	fi

	export PATH=$PATH:`pwd`
	krak2 --version
	popd # $TMPDIR/pjvm-ci
fi # ! krak2

python3 --version
echo "Running tests on CPython"
python3 -m unittest discover

if pypy3 --version
then
	echo "Running tests on PyPy"
	pypy3 -m unittest discover
else
	echo "PyPy3 unavailable or non-functional, skipping"
fi