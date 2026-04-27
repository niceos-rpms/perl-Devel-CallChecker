# RU: Опциональные тесты (pod/threads и т.п.).
# EN: Optional tests (pod/threads, etc.).
%bcond_without optional_tests

Name:           perl-Devel-CallChecker
Version:        0.009
Release:        1%{?dist}
Summary:        Custom op checking attached to subroutines
Summary(ru):    Пользовательская проверка op, привязываемая к подпрограммам

License:        GPL-1.0-or-later OR Artistic-1.0-Perl
URL:            https://metacpan.org/release/Devel-CallChecker
Source0:        https://cpan.metacpan.org/modules/by-module/Devel/Devel-CallChecker-%{version}.tar.gz

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  perl
BuildRequires:  perl-devel
BuildRequires:  perl(Config)
BuildRequires:  perl(ExtUtils::CBuilder) >= 0.15
BuildRequires:  perl(ExtUtils::ParseXS)
BuildRequires:  perl(IO::File) >= 1.03
BuildRequires:  perl(Module::Build)
BuildRequires:  perl(Test::More)

%if %{with optional_tests}
BuildRequires:  perl(Test::Pod) >= 1.00
BuildRequires:  perl(Test::Pod::Coverage)
BuildRequires:  perl(Thread::Semaphore)
BuildRequires:  perl(threads)
BuildRequires:  perl(threads::shared)
%endif

Requires:       perl(DynaLoader)
Requires:       perl(DynaLoader::Functions) >= 0.001

%{?perl_default_filter}

# RU: Убираем приватные тестовые модули из provides/requires.
# EN: Drop private test-only modules from provides/requires.
%global __requires_exclude %{?__requires_exclude:%__provides_exclude|}^perl\\((t::LoadXS|t::WriteHeader)\\)$
%global __provides_exclude_from %{?__provides_exclude_from:%__provides_exclude_from|}^%{_libexecdir}

%description
This module makes features of the Perl 5.14.0 C API available to XS modules on
older Perl versions. It centers around cv_set_call_checker, allowing XS code to
attach call checkers to Perl subroutines so resolvable calls can be mutated at
compile time.

%description -l ru
Модуль делает доступными для XS-модулей возможности C API Perl 5.14.0 на более
старых версиях Perl. Ключевая функция — cv_set_call_checker, позволяющая XS-коду
привязывать «проверку вызова» к подпрограммам, чтобы разрешаемые вызовы могли
изменяться на этапе компиляции.

%package        tests
Summary:        Tests for %{name}
Summary(ru):    Тесты для %{name}
BuildArch:      noarch
Requires:       %{name} = %{?epoch:%{epoch}:}%{version}-%{release}
Requires:       perl(Test::Harness)

%description -n %{name}-tests
Installed tests from %{name}. Execute them with "%{_libexecdir}/%{name}/test".

%description -l ru -n %{name}-tests
Установленные тесты %{name}. Запускайте через "%{_libexecdir}/%{name}/test".

%prep
%autosetup -n Devel-CallChecker-%{version}

# RU: Помогаем генераторам распознать Perl-скрипты.
# EN: Help generators recognize Perl scripts.
for f in t/*.t; do
    %{__perl} -i -MConfig -ple 'print $Config{startperl} if $. == 1 && !s{\A#!\s*perl\b}{$Config{startperl}}' "$f"
    chmod +x "$f"
done

%build
%{__perl} Build.PL --installdirs=vendor --optimize="%{optflags}"
./Build

%install
./Build install --destdir=%{buildroot} --create_packlist=0

# RU: Устанавливаем тесты и раннер.
# EN: Install tests and a test runner.
install -d %{buildroot}%{_libexecdir}/%{name}
cp -a t %{buildroot}%{_libexecdir}/%{name}/
rm -rf %{buildroot}%{_libexecdir}/%{name}/t/pod*

cat > %{buildroot}%{_libexecdir}/%{name}/test <<'EOF'
#!/bin/bash
set -e
# t/rules-dbm.t writes into CWD
DIR=$(mktemp -d)
trap 'rm -rf "$DIR"' EXIT
cp -a %{_libexecdir}/%{name}/* "$DIR"
pushd "$DIR" >/dev/null
prove -I . -j "$(getconf _NPROCESSORS_ONLN)"
EOF
chmod +x %{buildroot}%{_libexecdir}/%{name}/test

find %{buildroot} -type f -name .packlist -delete
find %{buildroot} -type f -name '*.bs' -size 0 -delete

%perl_process_packlist
%perl_gen_filelist

%{_fixperms} -c %{buildroot}

%check
./Build test

%files -f %{name}.files
%doc Changes README

%files tests
%{_libexecdir}/%{name}

%changelog
* Tue Jan 20 2026 NiceOS Team <niceos@ncsgp.ru> - 0.009-1
- Initial build for NiceOS (Первая сборка для НАЙС.ОС)
