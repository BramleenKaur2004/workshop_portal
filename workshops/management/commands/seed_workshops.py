from datetime import date, time, timedelta
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from workshops.models import Workshop

class Command(BaseCommand):
    help = "Seeds 14 realistic sample workshops for demonstration and testing of pagination."

    def handle(self, *args, **options):
        # 1. Get or create coordinator user
        user, created = User.objects.get_or_create(
            username='coordinator',
            defaults={
                'email': 'coordinator@cs.department.edu',
                'first_name': 'Alan',
                'last_name': 'Turing',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        if not user.is_superuser:
            user.is_superuser = True
            user.is_staff = True
            user.save()
        if created:
            user.set_password('PortalPass2026!')
            user.save()
            self.stdout.write(self.style.SUCCESS(f"Created demo coordinator user: '{user.username}'"))
        else:
            self.stdout.write(f"Using existing coordinator user: '{user.username}'")

        today = timezone.localdate()

        # 14 Sample Workshops covering diverse CS topics and dates
        sample_data = [
            {
                'title': 'Scalable Transformer Architectures & Attention Optimization',
                'speaker_name': 'Dr. Ashish Vaswani',
                'speaker_email': 'ashish@transformer.ai',
                'session_date': today + timedelta(days=2),
                'start_time': time(10, 0),
                'end_time': time(12, 30),
                'venue': 'Turing Auditorium A',
                'seat_limit': 120,
                'description': 'Exploring linear attention mechanisms, flash attention kernels, and hardware-aware deep learning compiler optimizations for multi-billion parameter models.',
                'status': Workshop.STATUS_APPROVED,
            },
            {
                'title': 'Formal Verification of Distributed Consensus Protocols',
                'speaker_name': 'Prof. Leslie Lamport',
                'speaker_email': 'lamport@turing.org',
                'session_date': today + timedelta(days=5),
                'start_time': time(14, 0),
                'end_time': time(16, 0),
                'venue': 'Von Neumann Seminar Hall',
                'seat_limit': 60,
                'description': 'Rigorous specification and mechanized proofs of correctness using TLA+ for Paxos and Raft distributed consensus algorithms.',
                'status': Workshop.STATUS_APPROVED,
            },
            {
                'title': 'Post-Quantum Lattice-Based Cryptography',
                'speaker_name': 'Dr. Peter Shor',
                'speaker_email': 'shor@mit.edu',
                'session_date': today + timedelta(days=8),
                'start_time': time(11, 0),
                'end_time': time(13, 0),
                'venue': 'Claude Shannon Cryptography Lab',
                'seat_limit': 45,
                'description': 'Comprehensive overview of Kyber and Dilithium schemes, learning with errors (LWE), and quantum attack mitigation.',
                'status': Workshop.STATUS_APPROVED,
            },
            {
                'title': 'Rust in Systems Programming & Memory Safety',
                'speaker_name': 'Steve Klabnik',
                'speaker_email': 'steve@rust-systems.org',
                'session_date': today + timedelta(days=11),
                'start_time': time(13, 30),
                'end_time': time(15, 30),
                'venue': 'Hopper Systems Lab 204',
                'seat_limit': 50,
                'description': 'Deep dive into borrow checker semantics, zero-cost abstractions, unsafe boundaries, and writing modern asynchronous OS kernels.',
                'status': Workshop.STATUS_APPROVED,
            },
            {
                'title': 'Zero-Knowledge Proofs in Decentralized Identity',
                'speaker_name': 'Prof. Shafi Goldwasser',
                'speaker_email': 'shafi@simons.berkeley.edu',
                'session_date': today + timedelta(days=14),
                'start_time': time(15, 0),
                'end_time': time(17, 0),
                'venue': 'Turing Auditorium B',
                'seat_limit': 90,
                'description': 'SNARKs and STARKs theoretical foundations and their real-world application in privacy-preserving verifiable credentials.',
                'status': Workshop.STATUS_APPROVED,
            },
            {
                'title': 'Neuromorphic Computing & Spiking Neural Networks',
                'speaker_name': 'Dr. Kwabena Boahen',
                'speaker_email': 'boahen@stanford.edu',
                'session_date': today + timedelta(days=17),
                'start_time': time(9, 30),
                'end_time': time(11, 30),
                'venue': 'Silicon Architecture Lab',
                'seat_limit': 35,
                'description': 'Event-driven brain-inspired silicon architectures for ultra-low power edge computing and robotic sensory processing.',
                'status': Workshop.STATUS_PROPOSED,
            },
            {
                'title': 'High-Throughput eBPF Observability in Cloud-Native Kernels',
                'speaker_name': 'Brendan Gregg',
                'speaker_email': 'brendan@kernel-perf.io',
                'session_date': today + timedelta(days=20),
                'start_time': time(14, 0),
                'end_time': time(16, 30),
                'venue': 'Hopper Systems Lab 204',
                'seat_limit': 55,
                'description': 'Dynamic instrumentation of production Linux kernels using modern eBPF tracing tools and performance profiling.',
                'status': Workshop.STATUS_APPROVED,
            },
            {
                'title': 'Human-AI Collaboration: Interaction Paradigms for LLMs',
                'speaker_name': 'Dr. Terry Winograd',
                'speaker_email': 'winograd@cs.stanford.edu',
                'session_date': today + timedelta(days=23),
                'start_time': time(10, 0),
                'end_time': time(12, 0),
                'venue': 'Engelbart Collaborative Studio',
                'seat_limit': 40,
                'description': 'User-centered design principles for prompt steering, generative co-piloting, and evaluating algorithmic bias.',
                'status': Workshop.STATUS_PROPOSED,
            },
            {
                'title': 'Autonomous Robotics: SLAM with Event Cameras',
                'speaker_name': 'Prof. Sebastian Thrun',
                'speaker_email': 'thrun@robotics.stanford.edu',
                'session_date': today + timedelta(days=26),
                'start_time': time(13, 0),
                'end_time': time(15, 30),
                'venue': 'Robotics Test Arena',
                'seat_limit': 30,
                'description': 'Simultaneous localization and mapping in high-speed, dynamic lighting environments using neuromorphic event-based vision.',
                'status': Workshop.STATUS_APPROVED,
            },
            {
                'title': 'Database Internals: LSM-Trees vs B+ Trees under NVMe',
                'speaker_name': 'Prof. Andy Pavlo',
                'speaker_email': 'pavlo@cs.cmu.edu',
                'session_date': today + timedelta(days=30),
                'start_time': time(11, 0),
                'end_time': time(13, 0),
                'venue': 'Codd Data Systems Room',
                'seat_limit': 75,
                'description': 'Empirical benchmarking of write-amplification and index compression trade-offs on modern flash NVMe devices.',
                'status': Workshop.STATUS_APPROVED,
            },
            {
                'title': 'Automated Program Synthesis using Large Language Models',
                'speaker_name': 'Dr. Armando Solar-Lezama',
                'speaker_email': 'asolar@csail.mit.edu',
                'session_date': today + timedelta(days=33),
                'start_time': time(14, 0),
                'end_time': time(16, 0),
                'venue': 'Turing Seminar Room A',
                'seat_limit': 50,
                'description': 'Combining sketch-based constraint solving with transformer priors to synthesize provably correct code.',
                'status': Workshop.STATUS_APPROVED,
            },
            {
                'title': 'Federated Learning across Heterogeneous Clinical Datasets',
                'speaker_name': 'Dr. Mihaela van der Schaar',
                'speaker_email': 'mvds@cam.ac.uk',
                'session_date': today + timedelta(days=36),
                'start_time': time(15, 0),
                'end_time': time(17, 30),
                'venue': 'Medical Informatics Center',
                'seat_limit': 65,
                'description': 'Addressing non-IID data distribution, client drift, and differential privacy guarantees in medical imaging consortia.',
                'status': Workshop.STATUS_APPROVED,
            },
            {
                'title': 'Quantum Error Correction via Surface Codes',
                'speaker_name': 'Dr. John Preskill',
                'speaker_email': 'preskill@caltech.edu',
                'session_date': today + timedelta(days=40),
                'start_time': time(10, 0),
                'end_time': time(12, 0),
                'venue': 'Quantum Computing Lab',
                'seat_limit': 40,
                'description': 'Fault-tolerant quantum thresholds, topological syndrome measurement, and lattice surgery.',
                'status': Workshop.STATUS_PROPOSED,
            },
            {
                'title': 'GPU Accelerated Graph Algorithms with CUDA & RAPIDS',
                'speaker_name': 'Dr. Tim Dettmers',
                'speaker_email': 'tim@graph-gpu.edu',
                'session_date': today + timedelta(days=45),
                'start_time': time(13, 0),
                'end_time': time(15, 30),
                'venue': 'High Performance Computing Lab',
                'seat_limit': 80,
                'description': 'Parallel graph traversal, PageRank, and community detection on terabyte-scale datasets leveraging multi-GPU clusters.',
                'status': Workshop.STATUS_APPROVED,
            },
        ]

        created_count = 0
        for item in sample_data:
            workshop, was_created = Workshop.objects.get_or_create(
                title=item['title'],
                speaker_name=item['speaker_name'],
                session_date=item['session_date'],
                defaults={**item, 'created_by': user}
            )
            if was_created:
                created_count += 1

        self.stdout.write(self.style.SUCCESS(f"Successfully seeded {created_count} new workshops (Total in DB: {Workshop.objects.count()})."))
